"""Standalone PostgreSQL 17 batch API; original source SQL performs all evaluation."""

import hashlib
import os
from pathlib import Path
from typing import Any, cast, LiteralString

import psycopg
from psycopg import sql

from .source import PACKAGE, PROFILE_ID, instrument, registry, render, verify_bundle
from .transport import ProfileError, bind_inputs, bind_parameters

ROOT = PACKAGE.parents[2]


def _source_files(base: Path) -> dict[str, str]:
    return {
        str(path.relative_to(base)): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(base.rglob("*"))
        if path.is_file()
        and not any(
            part in {"__pycache__", "build", "dist"} or part.endswith(".egg-info")
            for part in path.relative_to(base).parts
        )
        and (path.suffix in {".py", ".sql", ".json"} or path.name == "LICENSE")
    }


# Pin the source mirror at import, so mutation after import cannot forge a fresh run.
IMPORTED_SOURCES = _source_files(PACKAGE)
REGISTRY_SHA = IMPORTED_SOURCES["registry.json"]


def verify_runtime(root: Path) -> None:
    if _source_files(PACKAGE) != IMPORTED_SOURCES:
        raise ProfileError("runtime_changed", "Executing package source changed after import")
    selected = root / "packages/sql/openfdd_profile"
    if not selected.is_dir() or _source_files(selected) != IMPORTED_SOURCES:
        raise ProfileError("source_mismatch", "Selected root differs from executing SQL target")
    verify_bundle()


def list_rules() -> list[str]:
    return [rule["cardId"] for rule in registry()["rules"]]


def _evaluate(
    rule_id: str,
    timestamps: Any,
    columns: Any,
    parameters: dict | None = None,
    *,
    root: Path = ROOT,
    dsn: str | None = None,
    capture: bool = False,
) -> dict:
    """Evaluate one equipment history. No resampling, streaming or DuckDB approximation."""
    root = Path(root).resolve()
    verify_runtime(root)
    profile = next((item for item in registry()["rules"] if item["cardId"] == rule_id), None)
    if profile is None:
        raise ProfileError("unknown_rule", "Unknown source-profile rule", "/ruleId")
    overrides, poll, parameter_diagnostics = bind_parameters(
        profile, parameters if parameters is not None else {}
    )
    ticks, rows, adapted = bind_inputs(profile, timestamps, columns)
    query, values, literals = render(profile, overrides, poll)
    projected, proof = instrument(query, literals, profile["sourceRuleId"])
    if capture:
        from .capture import projection

        projected = projection(projected, profile, literals)
    selected_dsn = dsn or os.environ.get("OBA_POSTGRES_DSN")
    if not selected_dsn:
        raise ProfileError("missing_runtime", "PostgreSQL 17 DSN required")
    connection = None
    try:
        connection = psycopg.connect(selected_dsn)
        if connection.info.server_version // 10000 != 17:
            raise ProfileError(
                "unsupported_runtime", "This source profile requires PostgreSQL major 17"
            )
        connection.execute("SET LOCAL TIME ZONE 'UTC'")
        connection.execute("SET LOCAL client_encoding TO 'UTF8'")
        connection.execute("SET LOCAL search_path TO pg_temp,pg_catalog")
        connection.execute("SET LOCAL statement_timeout='30s'")
        roles = profile["requiredColumns"] + profile["optionalColumns"]
        definition = sql.SQL(",").join(
            sql.SQL("{} double precision").format(sql.Identifier(role)) for role in roles
        )
        connection.execute(
            sql.SQL(
                "CREATE TEMP TABLE history(equipment_id text,timestamp_utc timestamptz,{}) ON COMMIT DROP"
            ).format(definition)
        )
        if rows:
            with connection.cursor() as cursor:
                cursor.executemany(
                    sql.SQL("INSERT INTO history VALUES({})").format(
                        sql.SQL(",").join(sql.Placeholder() for _ in range(len(roles) + 2))
                    ),
                    rows,
                )
        connection.execute("ANALYZE history")
        record = connection.execute(cast(LiteralString, projected)).fetchone()
        assert record is not None
        result = record[0]
        server = connection.execute("SHOW server_version").fetchone()
        assert server is not None
        result["executionDiagnostics"] = {
            "profileId": PROFILE_ID,
            "adapterId": "oba-si-to-openfdd-16b34032-v1",
            "postgresVersion": server[0],
            "clockMicroseconds": [str(value) for value in ticks],
            "wireInputs": adapted,
            "internalConstants": profile["internalConstants"],
            "registrySha256": REGISTRY_SHA,
            **parameter_diagnostics,
            **proof,
        }
        # Source arithmetic, float8/numeric routing and suppression are all inside PG.
        # Python never derives status, counters, raw flags or sourceSummary values.
        if capture:
            from .capture import enrich

            result = enrich(
                result, profile, ticks, values, parameter_diagnostics, projected, literals
            )
        verify_runtime(root)
        return result
    except psycopg.Error as error:
        raise ProfileError(
            "source_evaluation_error",
            f"PostgreSQL refused source evaluation ({error.sqlstate}): {error.diag.message_primary}",
        ) from error
    finally:
        if connection is not None:
            connection.rollback()
            connection.close()


def evaluate(
    rule_id: str,
    timestamps: Any,
    columns: Any,
    parameters: dict | None = None,
    *,
    root: Path = ROOT,
    dsn: str | None = None,
) -> dict:
    """Native Source evaluation with exact five-field results and typed SQL capture."""
    return _evaluate(rule_id, timestamps, columns, parameters, root=root, dsn=dsn, capture=True)


def evaluate_with_diagnostics(
    rule_id: str,
    timestamps: Any,
    columns: Any,
    parameters: dict | None = None,
    *,
    root: Path = ROOT,
    dsn: str | None = None,
) -> dict:
    """One actual native PG evaluation with numeric series and versioned typed capture."""
    return _evaluate(rule_id, timestamps, columns, parameters, root=root, dsn=dsn, capture=True)
