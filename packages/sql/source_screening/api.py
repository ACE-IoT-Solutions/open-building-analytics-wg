"""Standalone PostgreSQL17 target. Source SQL performs every scientific decision."""

import os
import tomllib
from importlib.metadata import version as installed_version
from typing import LiteralString, cast

from .binding import PACKAGE, IDS, available, ScreeningSQLError
from . import transport, source


def implementation_version():
    source_metadata = PACKAGE / "pyproject.toml"
    if source_metadata.exists():
        return tomllib.loads(source_metadata.read_text())["project"]["version"]
    return installed_version("oba-ahu-screening-sql")


def list_rules():
    return list(IDS)


def evaluate(
    rule_id,
    timestamps_utc,
    columns,
    parameters=None,
    *,
    screening_binding=None,
    dsn=None,
    root=None,
    engine="postgres",
):
    return evaluate_with_diagnostics(
        rule_id,
        timestamps_utc,
        columns,
        parameters,
        screening_binding=screening_binding,
        dsn=dsn,
        root=root,
        engine=engine,
    )[0]


def runtime_files():
    return {
        str(p.relative_to(PACKAGE)): source.digest(p.read_bytes())
        for p in PACKAGE.rglob("*")
        if p.is_file()
        and "__pycache__" not in p.parts
        and (p.suffix in {".py", ".sql", ".json"})
        and "catalog" not in p.parts
    }


IMPORTED = runtime_files()


def evaluate_with_diagnostics(
    rule_id,
    timestamps_utc,
    columns,
    parameters=None,
    *,
    screening_binding=None,
    dsn=None,
    root=None,
    engine="postgres",
):
    # Exact availability/card capability precedes payload, runtime resources, engine or DSN.
    rule = available(rule_id, root)
    if engine != "postgres":
        raise ScreeningSQLError("unsupported_engine", "AHU screening requires PostgreSQL17")
    if runtime_files() != IMPORTED:
        raise ScreeningSQLError("source_mismatch", "Executing SQL package changed after import")
    source.verify()
    overrides, poll = transport.parameters(rule, parameters)
    bound = transport.binding(rule, screening_binding)
    roles, rows = transport.inputs(rule, timestamps_utc, columns, bound)
    query, literals = source.render(rule, overrides, poll)
    projected, type_sql, evidence = source.projection(query, literals, rule)
    selected_dsn = dsn if dsn is not None else os.environ.get("OBA_POSTGRES_DSN")
    if not selected_dsn:
        raise ScreeningSQLError("missing_runtime", "PostgreSQL17 DSN required")
    import psycopg
    from psycopg import sql

    connection = None
    try:
        connection = psycopg.connect(selected_dsn)
        if connection.info.server_version // 10000 != 17:
            raise ScreeningSQLError("unsupported_runtime", "Only PostgreSQL17 is qualified")
        connection.execute("SET LOCAL TIME ZONE 'UTC'")
        connection.execute("SET LOCAL client_encoding TO 'UTF8'")
        connection.execute("SET LOCAL search_path TO pg_temp,pg_catalog")
        connection.execute("SET LOCAL statement_timeout='30s'")
        fields = sql.SQL(",").join(
            sql.SQL("{} double precision").format(sql.Identifier(r)) for r in roles
        )
        connection.execute(
            sql.SQL(
                "CREATE TEMP TABLE history(equipment_id text,timestamp_utc timestamptz,{}) ON COMMIT DROP"
            ).format(fields)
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
        row = connection.execute(cast(LiteralString, projected)).fetchone()
        if row is None:
            raise ScreeningSQLError("source_execution_error", "SQL projection returned no envelope")
        actual = row[0]
        cursor = connection.execute(cast(LiteralString, type_sql))
        types = cursor.fetchone()
        assert cursor.description is not None and types is not None
        evidence["sourceLiteralTypes"] = dict(
            zip([d.name for d in cursor.description], types, strict=True)
        )
        evidence.update(
            postgresVersion=connection.info.server_version,
            rows=len(rows),
            temporaryHistoryOnly=True,
            backendPid=connection.info.backend_pid,
            rollbackRequired=True,
        )
        if runtime_files() != IMPORTED:
            raise ScreeningSQLError("source_mismatch", "SQL package changed during evaluation")
        return actual, evidence
    except psycopg.Error as error:
        raise ScreeningSQLError(
            "source_execution_error", "PostgreSQL refused original source SQL", "", error.sqlstate
        ) from error
    finally:
        if connection is not None:
            try:
                connection.rollback()
                evidence["transactionRolledBack"] = True
            finally:
                connection.close()
