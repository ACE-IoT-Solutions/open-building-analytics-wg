"""Database plumbing; SQL owns readiness, demand decisions and all screening math."""

from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

from .values import number

BASE = Path(__file__).parent
CELL_ROLES = {
    "airflow": ("flow", "flowSetpoint"),
    "zone-temperature": ("zoneTemperature", "heatingSetpoint", "coolingSetpoint"),
    "reheat-differential": ("downstreamTemperature", "upstreamTemperature"),
}


@contextmanager
def connect(backend, dsn=None) -> Iterator[Any]:
    if backend == "postgres":
        import psycopg
        from psycopg.types.numeric import FloatBinaryDumper

        if type(dsn) is not str or not dsn:
            raise ValueError("An explicit PostgreSQL DSN is required")
        connection = psycopg.connect(dsn, autocommit=False)
        connection.adapters.register_dumper(float, FloatBinaryDumper)
    elif backend == "duckdb":
        import duckdb

        connection = duckdb.connect(":memory:")
    else:
        raise ValueError("Unknown SQL backend")
    try:
        yield connection
    finally:
        connection.close()


def relation(connection, backend, name, names, kinds, rows):
    # Every SQL identifier/type originates in this module's static declarations.
    ddl = ", ".join(f"{key} {kind}" for key, kind in zip(names, kinds, strict=True))
    connection.execute(f"CREATE TEMP TABLE {name} ({ddl})")
    if not rows:
        return
    marker = "%s" if backend == "postgres" else "?"
    statement = f"INSERT INTO {name} VALUES ({', '.join([marker] * len(names))})"
    cursor = connection.cursor() if backend == "postgres" else connection
    try:
        cursor.executemany(statement, rows)
    finally:
        if backend == "postgres":
            cursor.close()


def fetch(connection, backend, statement):
    if backend == "postgres":
        with connection.cursor(binary=True) as cursor:
            cursor.execute(statement)
            names = [column.name for column in cursor.description]
            return [dict(zip(names, row, strict=True)) for row in cursor.fetchall()]
    cursor = connection.execute(statement)
    names = [column[0] for column in cursor.description]
    return [dict(zip(names, row, strict=True)) for row in cursor.fetchall()]


def install(connection, backend):
    names = (
        ("duckdb",)
        if backend == "duckdb"
        else ("postgres-parts", "postgres-underflow", "postgres-overflow", "postgres-operations")
    )
    for name in names:
        connection.execute((BASE / "_primitives" / (name + ".sql")).read_text())


def statement(connection, folder, name):
    connection.execute((BASE / folder / (name + ".sql")).read_text())


def _occupied(cell, encoding, lexical):
    if encoding == "boolean":
        return (1 if cell else 0) if type(cell) is bool else None
    value = number(cell, lexical=lexical)
    return int(value) if value is not None and value in (0.0, 1.0) else None


def run(
    connection, backend, definition, encoding, calibration, floor, ticks, columns, *, lexical=False
):
    key = definition["channel"].removeprefix("vpacc.")
    occupancy = columns[definition["roles"]["occupied"]]
    rows = [(i, tick, _occupied(occupancy[i], encoding, lexical)) for i, tick in enumerate(ticks)]
    relation(
        connection,
        backend,
        "vpc_input",
        ("source_row", "tick", "occupied"),
        ("BIGINT", "BIGINT", "SMALLINT"),
        rows,
    )
    values = [calibration[k] for k in ("mu", "sigma", "kPlus", "kMinus", "hPlus", "hMinus")]
    relation(
        connection,
        backend,
        "vpc_params",
        ("channel_key", "mu", "sigma", "k_plus", "k_minus", "h_plus", "h_minus", "coverage_floor"),
        ("VARCHAR", *("DOUBLE PRECISION",) * 7),
        [(key, *values, floor)],
    )
    statement(connection, "fold", "readiness")
    commands = []
    if key == "reheat-differential":
        ready = fetch(
            connection,
            backend,
            "SELECT source_row FROM vpc_readiness WHERE occupied_state = 'ready' "
            "ORDER BY source_row",
        )
        cells = columns[definition["roles"]["reheatCommand"]]
        commands = [
            (row["source_row"], number(cells[row["source_row"]], lexical=lexical)) for row in ready
        ]
    relation(
        connection,
        backend,
        "vpc_command",
        ("source_row", "command"),
        ("BIGINT", "DOUBLE PRECISION"),
        commands,
    )
    statement(connection, "fold", "demands")
    demanded = fetch(
        connection,
        backend,
        "SELECT source_row FROM vpc_demands WHERE needs_cells IS TRUE ORDER BY source_row",
    )
    cells = []
    for row in demanded:
        i = row["source_row"]
        current = [
            number(columns[definition["roles"][role]][i], lexical=lexical)
            for role in CELL_ROLES[key]
        ]
        cells.append((i, *current, *((None,) * (3 - len(current)))))
    relation(
        connection,
        backend,
        "vpc_cells",
        ("source_row", "a", "b", "c"),
        ("BIGINT", "DOUBLE PRECISION", "DOUBLE PRECISION", "DOUBLE PRECISION"),
        cells,
    )
    statement(connection, "rules", key)
    for name in ("normalization", "chart", "summary"):
        statement(connection, "fold", name)
    rows = fetch(connection, backend, "SELECT * FROM vpc_results ORDER BY source_row")
    summary = fetch(connection, backend, "SELECT * FROM vpc_summary")
    return rows, summary[0]
