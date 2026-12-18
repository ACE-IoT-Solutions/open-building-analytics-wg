"""Installed-only, selected-ID-first physical/card availability; no checkout fallback."""

import hashlib
from importlib import metadata as distributions
import json
from pathlib import Path
import sys
from typing import Any, NoReturn, cast

from .admission import SOURCES
from .errors import PROFILE, Refusal

BASE = Path(__file__).parent
IDS = {"openfdd." + slug: source for source, slug in SOURCES.items()}
PROFILES = {
    "oba-schedule-runtime-postgres-v1": "postgres",
    "oba-schedule-runtime-duckdb-v1": "duckdb",
}


def fail(source, message) -> NoReturn:
    raise Refusal(source, "invalid_configuration", "/card", message)


def read(path, source):
    try:
        return json.loads(path.read_bytes())
    except (OSError, ValueError):
        fail(source, "Installed schedule/runtime metadata is absent or malformed.")


def verify(source):
    from ..source_artifact import verify as verify_artifact

    try:
        verify_artifact(BASE.parent)
    except (OSError, ValueError, KeyError, TypeError):
        fail(source, "Installed twelve-rule source artifact closure is invalid.")
    excluded = {BASE / "_artifact.json", BASE / "artifact_lock.json"}
    members = {}
    for path in BASE.rglob("*"):
        relative = path.relative_to(BASE)
        if path.is_symlink():
            fail(source, "Installed schedule/runtime payload has a symbolic link.")
        if (
            path.is_file()
            and path not in excluded
            and not (path.suffix == ".pyc" and "__pycache__" in relative.parts)
        ):
            members[relative.as_posix()] = path
    lock = read(BASE / "artifact_lock.json", source)
    if type(lock) is not dict or set(lock) != {"manifestSha256"}:
        fail(source, "Installed schedule/runtime artifact lock is malformed.")
    try:
        raw = (BASE / "_artifact.json").read_bytes()
        if (
            type(lock["manifestSha256"]) is not str
            or hashlib.sha256(raw).hexdigest() != lock["manifestSha256"]
        ):
            fail(source, "Installed schedule/runtime artifact manifest differs.")
        manifest = json.loads(raw)
        files = manifest["files"]
        if type(files) is not dict or files.keys() != members.keys():
            fail(source, "Installed schedule/runtime payload membership differs.")
        for name, path in members.items():
            if (
                type(files[name]) is not str
                or hashlib.sha256(path.read_bytes()).hexdigest() != files[name]
            ):
                fail(source, "Installed schedule/runtime payload bytes differ.")
    except Refusal:
        raise
    except (OSError, ValueError, KeyError, TypeError):
        fail(source, "Installed schedule/runtime artifact closure is invalid.")


def dependency_gate(source, backend):
    if sys.version_info < (3, 13):
        fail(source, "SQL transport requires Python3.13 or later.")
    from packaging.specifiers import SpecifierSet
    from packaging.version import InvalidVersion

    try:
        if backend == "duckdb":
            if not SpecifierSet("==2.0.1").contains(distributions.version("duckdb")):
                fail(source, "SQL transport requires DuckDB2.0.1.")
        else:
            text = distributions.version("psycopg")
            binary = distributions.version("psycopg-binary")
            if not SpecifierSet(">=3.3,<4").contains(text) or text != binary:
                fail(source, "SQL transport requires matching psycopg/binary>=3.3,<4.")
    except (distributions.PackageNotFoundError, InvalidVersion):
        fail(source, "Installed SQL runtime distributions are unavailable.")


def preflight(selected, profile):
    if type(selected) is not str or selected not in IDS:
        raise Refusal(None, "unknown_rule", "/ruleId", "Unknown schedule/runtime rule.")
    source = IDS[selected]
    slug = SOURCES[source]
    card = read(BASE / "cards" / (slug + ".json"), source)
    verify(source)
    implementations = card.get("implementations") if type(card) is dict else None
    capability = implementations.get("sql") if type(implementations) is dict else None
    pipeline = card.get("pipeline") if type(card) is dict else None
    binding = pipeline.get("scheduleRuntime") if type(pipeline) is dict else None
    if (
        type(card) is not dict
        or card.get("id") != selected
        or card.get("family") != "openfdd"
        or binding != {"profileId": PROFILE, "sourceId": source}
        or type(capability) is not dict
    ):
        fail(source, "Installed schedule/runtime card binding is inconsistent.")
    capability = cast(dict[str, Any], capability)
    if capability.get("status") == "not_implemented" and capability.get("path") is None:
        raise Refusal(
            source, "not_implemented", "/ruleId", "Native SQL implementation is unavailable."
        )
    if (
        capability.get("status") not in ("implemented", "verified")
        or capability.get("path") != f"packages/sql/schedule_runtime/rules/{slug}.sql"
        or capability.get("expressible") is not True
        or capability.get("reason") is not None
    ):
        fail(source, "Installed schedule/runtime capability is inconsistent.")
    if type(profile) is not str or profile not in PROFILES:
        raise Refusal(
            source,
            "invalid_configuration",
            "/profileId",
            "An explicit SQL backend profile is required.",
        )
    backend = PROFILES[profile]
    dependency_gate(source, backend)
    return source, backend
