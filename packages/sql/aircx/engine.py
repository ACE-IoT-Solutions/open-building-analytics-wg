"""Typed native relation plumbing; all conversion, arithmetic and collectors are SQL."""

from contextlib import contextmanager
from pathlib import Path

BASE = Path(__file__).parent


@contextmanager
def connect(backend, dsn=None):
    if backend == "postgres":
        import psycopg
        from psycopg.types.numeric import FloatBinaryDumper

        if type(dsn) is not str or not dsn:
            raise ValueError("Explicit owned PostgreSQL DSN required")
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


def relation(connection, backend, name, fields, kinds, rows):
    # Names/types originate only in this package, never interpolated caller strings.
    ddl = ", ".join(key + " " + kind for key, kind in zip(fields, kinds, strict=True))
    connection.execute("CREATE TEMP TABLE " + name + " (" + ddl + ")")
    if not rows:
        return
    marker = "%s" if backend == "postgres" else "?"
    statement = "INSERT INTO " + name + " VALUES (" + ", ".join([marker] * len(fields)) + ")"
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
            names = [item.name for item in cursor.description]
            return [dict(zip(names, row, strict=True)) for row in cursor.fetchall()]
    cursor = connection.execute(statement)
    names = [item[0] for item in cursor.description]
    return [dict(zip(names, row, strict=True)) for row in cursor.fetchall()]


def install_primitives(connection, backend):
    prefix = BASE / "_primitives"
    if not prefix.exists():
        prefix = BASE.parent / "unitary_fcu/primitives"
    names = (
        ("duckdb",)
        if backend == "duckdb"
        else ("postgres-parts", "postgres-underflow", "postgres-overflow", "postgres-operations")
    )
    for name in names:
        connection.execute((prefix / (name + ".sql")).read_text())


def install_timers(connection, backend):
    connection.execute((BASE / "primitives" / (backend + ".sql")).read_text())
    connection.execute((BASE / "stages/integer-powers.sql").read_text())
