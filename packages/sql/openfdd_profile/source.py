"""Pinned MIT SQL/renderer loading and projection-only instrumentation."""

import hashlib
import importlib.util
import json
from pathlib import Path
from typing import Any

from .transport import ProfileError

PACKAGE = Path(__file__).resolve().parent
UPSTREAM = PACKAGE / "upstream"
BUNDLE_SHA = "532aebce790a0ba87491154d27be91be8e4cc96dc2b39bcea3dfc19908e42bf0"
PROFILE_ID = "openfdd-postgres-16b34032-v1"
REGISTRY_SHA = "98c7a79a737e4007161885124b1c82629a5ae1ab4c02ac950c6cc622222b2bd6"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_bundle() -> None:
    path = UPSTREAM / "render-bundle-manifest.json"
    if sha(path) != BUNDLE_SHA:
        raise ProfileError("source_mismatch", "Pinned source manifest differs")
    manifest = json.loads(path.read_text())
    expected_files = set(manifest["files"]) | {"render-bundle-manifest.json"}
    actual_files = {
        p.relative_to(UPSTREAM).as_posix()
        for p in UPSTREAM.rglob("*")
        if p.is_file() and "__pycache__" not in p.parts
    }
    if actual_files != expected_files:
        raise ProfileError("source_mismatch", "Pinned 38-member vendor bundle inventory differs")
    for name, expected in manifest["files"].items():
        if sha(UPSTREAM / name) != expected:
            raise ProfileError("source_mismatch", "Pinned upstream file differs", name)


def registry() -> dict:
    path = PACKAGE / "registry.json"
    if sha(path) != REGISTRY_SHA:
        raise ProfileError("source_mismatch", "Immutable profile registry differs")
    return json.loads(path.read_text())


def renderer() -> Any:
    verify_bundle()
    spec = importlib.util.spec_from_file_location(
        "oba_pinned_openfdd_sql", UPSTREAM / "sql/fdd/render_rule.py"
    )
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def render(profile: dict, overrides: dict, poll: float) -> tuple[str, dict, dict]:
    module = renderer()
    query, values, _ = module._render(
        profile["sourceRuleId"], poll_seconds=poll, overrides=overrides
    )
    template = (UPSTREAM / profile["sqlFile"]).read_text()
    literals = {
        key: module._format_value(values[key])
        for key in sorted(set(module._PLACEHOLDER.findall(template)))
    }
    return query, values, literals


def instrument(query: str, literals: dict, source_rule: str) -> tuple[str, dict]:
    """Two passthrough columns only; preserve each original source CTE/expression."""
    needle = "final AS (\n  SELECT\n    equipment_id,\n    held_seconds,"
    changed = "final AS (\n  SELECT\n    equipment_id,\n    timestamp_utc,\n    raw_fault,\n    held_seconds,"
    tail_marker = "\nSELECT\n  f.equipment_id,"
    if query.count(needle) != 1 or query.count(tail_marker) != 1:
        raise ProfileError("source_shape", "Pinned SQL projection markers changed")
    original_prefix, tail = query.split(tail_marker)
    prefix = original_prefix.replace(needle, changed)
    original_summary = tail_marker.lstrip("\n") + tail.rstrip().removesuffix(";")
    # Removing only our two passthrough columns must recover the original CTE bytes.
    if prefix.replace(changed, needle) != original_prefix:
        raise ProfileError("source_shape", "Projection changed original CTEs")
    sql = (PACKAGE / "projection.sql").read_text()
    extra = "'{}'::jsonb"
    if source_rule == "FC4":
        extra = """(SELECT jsonb_build_object(
          'operatingState', jsonb_agg(m.op_mode ORDER BY m.timestamp_utc),
          'entriesMinOA', jsonb_agg(hh.entries_min_oa ORDER BY m.timestamp_utc),
          'entriesEconomizer', jsonb_agg(hh.entries_econ ORDER BY m.timestamp_utc),
          'entriesMechanical', jsonb_agg(hh.entries_mech ORDER BY m.timestamp_utc),
          'entriesHeating', jsonb_agg(hh.entries_htg ORDER BY m.timestamp_utc),
          'modeKnown', jsonb_agg(hh.mode_known ORDER BY m.timestamp_utc),
          'modeOn', jsonb_agg(hh.mode_on ORDER BY m.timestamp_utc))
          FROM modes m JOIN hourly hh USING(equipment_id,timestamp_utc))"""
    types = []
    for key, text in literals.items():
        types += [
            "'" + key + "'",
            f"jsonb_build_object('text','{text}','pgType',pg_typeof({text})::text)",
        ]
    replacements = {
        "__ORIGINAL_CTES__": prefix,
        "__ORIGINAL_SUMMARY__": original_summary,
        "__FLOOR__": literals["MINIMUM_ACTIVE_COVERAGE_PCT"],
        "__LITERAL_TYPES__": "jsonb_build_object(" + ",".join(types) + ")",
        "__FC4_DIAGNOSTICS__": extra,
    }
    for key, value in replacements.items():
        sql = sql.replace(key, value)
    return sql, {
        "originalRenderedSqlSha256": hashlib.sha256(query.encode()).hexdigest(),
        "originalCTEsSha256": hashlib.sha256(original_prefix.encode()).hexdigest(),
        "instrumentedSqlSha256": hashlib.sha256(sql.encode()).hexdigest(),
        "originalCTEsPreservedExceptPassthrough": True,
    }
