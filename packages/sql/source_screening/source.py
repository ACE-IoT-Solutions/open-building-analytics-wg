"""Pinned source SQL compiler and reversible projection; no detector evaluation in Python."""

import hashlib
import importlib.util
import json

from .binding import PACKAGE, PROFILE, ScreeningSQLError as Error

RESOURCE_SHA = "e7102a12b8e8f083fe7997c6de11ecfd8604a17a3b284d867ad0b6d5a3ba0bef"


def digest(body):
    return hashlib.sha256(body).hexdigest()


def verify():
    body = (PACKAGE / "resources.json").read_bytes()
    if digest(body) != RESOURCE_SHA:
        raise Error("source_mismatch", "Immutable SQL resource manifest differs")
    expected = json.loads(body)
    actual = {
        str(p.relative_to(PACKAGE))
        for folder in ["upstream", "codec", "bindings"]
        for p in (PACKAGE / folder).rglob("*")
        if p.is_file() and "__pycache__" not in p.parts
    }
    if actual != set(expected):
        raise Error("source_mismatch", "SQL source member inventory differs")
    for name, sha in expected.items():
        if digest((PACKAGE / name).read_bytes()) != sha:
            raise Error("source_mismatch", "SQL source member differs", name)


def render(rule, overrides, poll):
    verify()
    path = PACKAGE / "upstream/sql/fdd/render_rule.py"
    spec = importlib.util.spec_from_file_location("oba_screening_original_sql_renderer", path)
    if spec is None or spec.loader is None:
        raise Error("source_mismatch", "Cannot load pinned source compiler")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    query, values, _ = module._render(rule["sourceRuleId"], poll_seconds=poll, overrides=overrides)
    template = (PACKAGE / "upstream" / rule["source"]["template"]).read_text()
    literals = {
        key: module._format_value(values[key])
        for key in sorted(set(module._PLACEHOLDER.findall(template)))
    }
    return query, literals


def projection(query, literals, rule):
    marker = "\nSELECT\n"
    start = query.rfind(marker)
    old = "final AS (\n  SELECT\n    equipment_id,\n    held_seconds,"
    new = "final AS (\n  SELECT\n    equipment_id,\n    timestamp_utc,\n    raw_fault,\n    held_seconds,"
    prefix, tail = query[:start], query[start:].strip().removesuffix(";")
    if start < 0 or prefix.count(old) != 1:
        raise Error("source_mismatch", "Pinned SQL final projection shape differs")
    changed = prefix.replace(old, new)
    if changed.replace(new, old) != prefix:
        raise Error("source_mismatch", "Projection altered original CTEs")
    three = rule["sourceRuleId"] in {"AHU-DUCTHI", "CMD-1"}
    replacements = {
        "__ORIGINAL_CTES__": changed,
        "__ORIGINAL_SUMMARY__": tail,
        "__PROFILE__": PROFILE,
        "__NO_PROOF__": "FALSE" if three else "COALESCE((SELECT no_run_proof FROM rp LIMIT 1),0)=1",
        "__ACTIVE__": "SUM(held_seconds)"
        if three
        else "SUM(CASE WHEN proof_active=1 THEN held_seconds ELSE 0.0 END)",
        "__SOURCE_ACTIVE__": "" if three else ",'activeHours',active_hours::text",
    }
    text = (PACKAGE / "projection.sql").read_text()
    for token, value in replacements.items():
        text = text.replace(token, value)
    # All scalar expressions below are diagnostic type inspection only, not a result evaluator.
    type_sql = "SELECT " + ",".join(
        f'pg_typeof({value})::text AS "{key}"' for key, value in literals.items()
    )
    return (
        text,
        type_sql,
        dict(
            originalRenderedSqlSha256=digest(query.encode()),
            originalCTEsSha256=digest(prefix.encode()),
            instrumentedSqlSha256=digest(text.encode()),
            originalCTEsPreservedExceptPassthrough=True,
            sourceLiterals=literals,
        ),
    )
