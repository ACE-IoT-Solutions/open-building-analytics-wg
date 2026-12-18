"""Owned SQL I/O; no detector arithmetic, fallback, public error rewriting, or Source calls."""

from contextlib import contextmanager
from typing import Any

from . import diagnostics


class Connection:
    def __init__(self, raw, backend):
        self.raw, self.backend = raw, backend
        self.cursor: Any = None
        self.sql: str | None = None
        self.parameters: Any = None

    def execute(self, sql, parameters=()):
        self.sql, self.parameters = sql, parameters
        if self.backend == "postgres":
            if self.cursor is not None:
                self.cursor.close()
            self.cursor = self.raw.cursor(binary=True)
            self.cursor.execute(sql, parameters)
        else:
            self.cursor = self.raw.execute(sql.replace("%s", "?"), parameters)
        return self

    def many(self, sql, rows):
        if not rows:
            return
        if self.backend == "postgres":
            with self.raw.cursor() as cursor:
                cursor.executemany(sql, rows)
        else:
            self.raw.executemany(sql.replace("%s", "?"), rows)

    def script(self, sql):
        # Only authenticated owned DDL files; no caller-provided SQL fragments.
        if self.backend == "postgres":
            with self.raw.cursor() as cursor:
                cursor.execute(sql)
        else:
            self.raw.execute(sql)

    def rows(self):
        # Raw typed values persist before dict/key/type/cardinality assertions.
        names = [column[0] for column in self.cursor.description]
        raw_rows = self.cursor.fetchall()
        diagnostics.fetched(self.backend, self.sql, self.parameters, names, raw_rows)
        if len(names) != len(set(names)):
            raise RuntimeError("Duplicate native output columns")
        return [dict(zip(names, row, strict=True)) for row in raw_rows]

    def one(self):
        rows = self.rows()
        if len(rows) != 1:
            raise RuntimeError("Expected one native observation")
        return rows[0]


@contextmanager
def connect(backend, dsn):
    if backend == "postgres":
        if type(dsn) is not str or not dsn:
            raise ValueError("PostgreSQL requires an explicit owned DSN")
        import psycopg
        from psycopg.types.numeric import FloatBinaryDumper

        raw = psycopg.connect(dsn)
        raw.adapters.register_dumper(float, FloatBinaryDumper)
    elif backend == "duckdb":
        import duckdb

        raw = duckdb.connect(":memory:")
    else:
        raise ValueError("Unknown explicit SQL backend")
    try:
        connection = Connection(raw, backend)
        if backend == "postgres":
            connection.script("SET LOCAL TIME ZONE 'UTC'; SET LOCAL extra_float_digits = 3;")
            runtime = connection.execute(
                "SELECT version() AS version,current_setting('server_version_num') AS version_num, "
                "current_setting('server_encoding') AS encoding,datctype,datcollate "
                "FROM pg_database WHERE datname=current_database()"
            ).one()
            diagnostics.event("native-server-before-install", runtime)
            if (
                runtime["version_num"] != "170012"
                or runtime["encoding"] != "UTF8"
                or runtime["datctype"] != "C"
                or runtime["datcollate"] != "C"
            ):
                raise RuntimeError("Qualification requires PostgreSQL17.12/UTF8/C/C")
        yield connection
    finally:
        try:
            if backend == "postgres":
                raw.rollback()
        finally:
            raw.close()
