"""Native SQL graphs only; host owns typed transport and lexical formatting, never FDD math."""

from contextlib import contextmanager
import json
from pathlib import Path
from typing import Any

from .admission import SOURCES

BASE = Path(__file__).parent


class Connection:
    def __init__(self, raw, backend):
        self.raw = raw
        self.backend = backend
        self.cursor: Any = None
        self.last_sql: str | None = None
        self.last_parameters: Any = None

    def execute(self, sql, values=()):
        self.last_sql, self.last_parameters = sql, values
        if self.backend == "postgres":
            if self.cursor is not None:
                self.cursor.close()
            self.cursor = self.raw.cursor(binary=True)
            self.cursor.execute(sql, values)
        else:
            self.cursor = self.raw.execute(sql.replace("%s", "?"), values)
        return self

    def many(self, sql, values):
        if self.backend == "postgres":
            with self.raw.cursor() as cursor:
                cursor.executemany(sql, values)
        else:
            self.raw.executemany(sql.replace("%s", "?"), values)

    def script(self, text):
        # Multi-command DDL has no fetched scientific values. Fetches use binary typed columns.
        if self.backend == "postgres":
            with self.raw.cursor() as cursor:
                cursor.execute(text)
        else:
            self.raw.execute(text)

    def rows(self):
        names = [description[0] for description in self.cursor.description]
        native_rows = self.cursor.fetchall()
        from .diagnostics import fetched

        fetched(self.backend, self.last_sql, self.last_parameters, names, native_rows)
        return [dict(zip(names, row, strict=True)) for row in native_rows]

    def one(self):
        rows = self.rows()
        if len(rows) != 1:
            raise RuntimeError("Native SQL scalar/summary requires exactly one row")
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
    else:
        import duckdb

        raw = duckdb.connect(":memory:")
    try:
        connection = Connection(raw, backend)
        if backend == "postgres":
            connection.script("SET LOCAL TIME ZONE 'UTC'; SET LOCAL extra_float_digits = 3;")
            runtime = connection.execute(
                "SELECT version() AS version,current_setting('server_version_num') AS version_num, "
                "current_setting('server_encoding') AS encoding,datctype,datcollate "
                "FROM pg_database WHERE datname=current_database()"
            ).one()
            from .diagnostics import event

            event("native-server-before-install", runtime)
            if (
                runtime["version_num"] != "170012"
                or runtime["encoding"] != "UTF8"
                or runtime["datctype"] != "C"
                or runtime["datcollate"] != "C"
            ):
                raise RuntimeError("Qualification requires PostgreSQL17.12/UTF8/C/C")
        yield connection
    finally:
        if backend == "postgres":
            raw.rollback()
        raw.close()


def install(connection, backend):
    if backend == "postgres":
        primitive_files = [
            "postgres-parts.sql",
            "postgres-underflow.sql",
            "postgres-overflow.sql",
            "postgres-operations.sql",
        ]
        scalar_files = ["postgres/scalars.sql"]
    else:
        primitive_files = ["duckdb.sql"]
        scalar_files = [
            "duckdb/decimal-parts.sql",
            "duckdb/numeric-divide.sql",
            "duckdb/motor-threshold.sql",
            "duckdb/numeric-interface.sql",
            "duckdb/occupancy.sql",
        ]
    for name in primitive_files:
        connection.script((BASE / "primitives" / name).read_text())
    for name in scalar_files:
        if name == "duckdb/occupancy.sql":
            boundaries(connection)
        connection.script((BASE / name).read_text())


def boundaries(connection):
    """Load exact rational DATA; formatting only, no host scalar arithmetic."""
    data = json.loads((BASE / "scalar-data/occupancy-boundaries.json").read_bytes())["boundaries"]
    low, high, upper = (
        data[name]
        for name in (
            "half_min_subnormal",
            "negative_overflow_midpoint",
            "positive_fan_upper_midpoint",
        )
    )

    def text(row):
        return row["coefficient"] + "e-" + str(row["scale"])

    connection.script(
        "CREATE TEMP TABLE sr_occupancy_boundaries("
        "low_text VARCHAR,high_text VARCHAR,upper_text VARCHAR,"
        "low_bits VARCHAR,high_bits VARCHAR,upper_bits VARCHAR,"
        "low_exp BIGINT,high_exp BIGINT,upper_exp BIGINT)"
    )
    connection.execute(
        "INSERT INTO sr_occupancy_boundaries VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)",
        (
            text(low),
            text(high),
            text(upper),
            low["binarySignificand"],
            high["binarySignificand"],
            upper["binarySignificand"],
            low["binaryExponent"],
            high["binaryExponent"],
            upper["binaryExponent"],
        ),
    )


def literal(number):
    """Pinned renderer representation of an already computed native binary64, formatting only."""
    if type(number) is not float:
        raise RuntimeError("Native effective control must be binary64")
    return str(int(number)) if number.is_integer() else repr(number)


def parameters(connection, data):
    input_seeds = data.control_seeds
    connection.script("CREATE TEMP TABLE sr_control_seeds(name VARCHAR,value DOUBLE PRECISION)")
    connection.many("INSERT INTO sr_control_seeds VALUES (%s,%s)", sorted(input_seeds.items()))
    seed = {
        row["name"]: row["value"]
        for row in connection.execute(
            "SELECT name,value FROM sr_control_seeds ORDER BY name"
        ).rows()
    }
    from .diagnostics import bits

    if set(seed) != set(input_seeds) or any(
        bits(seed[name]) != bits(value) for name, value in input_seeds.items()
    ):
        raise RuntimeError("Native control input binary64 transport differs")
    effective = None
    division = None
    if data.source == "SHORT-CYCLE":
        confirm = "0"
    else:
        # Two statements make the original renderer's /60 then *60 rounding observable.
        connection.script(
            "CREATE TEMP TABLE sr_confirm_minutes AS SELECT "
            "oba_fcu_primitive.op_div(value, CAST(60.0 AS DOUBLE PRECISION)) AS minutes "
            "FROM sr_control_seeds WHERE name='confirm_seconds'"
        )
        division = connection.execute("SELECT minutes FROM sr_confirm_minutes").one()["minutes"]
        value = connection.execute(
            "SELECT oba_fcu_primitive.op_mul(minutes, CAST(60.0 AS DOUBLE PRECISION)) AS effective "
            "FROM sr_confirm_minutes"
        ).one()["effective"]
        effective = value
        confirm = literal(value)
    limit = None
    if data.source == "SCHED-MOTOR-OFFHRS":
        limit = connection.execute(
            "SELECT sr_motor_threshold(%s) AS threshold", (literal(seed["zone_sat_fraction"]),)
        ).one()["threshold"]
    connection.script(
        "CREATE TEMP TABLE sr_params(confirm_literal VARCHAR, comfort_low DOUBLE PRECISION, "
        "comfort_high DOUBLE PRECISION, zone_limit DOUBLE PRECISION, always_literal VARCHAR, "
        "max_starts_literal VARCHAR, min_short_literal VARCHAR, min_on_value DOUBLE PRECISION)"
    )
    from . import diagnostics

    diagnostics.parameters(
        data.source,
        input_seeds,
        seed,
        division,
        effective,
        {
            "confirm": confirm,
            "zone_fraction": literal(seed["zone_sat_fraction"])
            if "zone_sat_fraction" in seed
            else None,
            "always_on": literal(seed["always_on_pct"]) if "always_on_pct" in seed else None,
            "max_starts": literal(seed["max_starts_per_hour"])
            if "max_starts_per_hour" in seed
            else None,
            "min_shorts": literal(seed["min_short_cycles"]) if "min_short_cycles" in seed else None,
        },
        limit,
    )
    connection.execute(
        "INSERT INTO sr_params VALUES (%s,%s,%s,%s,%s,%s,%s,%s)",
        (
            confirm,
            seed.get("comfort_low"),
            seed.get("comfort_high"),
            limit,
            literal(seed["always_on_pct"]) if "always_on_pct" in seed else None,
            literal(seed["max_starts_per_hour"]) if "max_starts_per_hour" in seed else None,
            literal(seed["min_short_cycles"]) if "min_short_cycles" in seed else None,
            seed.get("min_on_seconds"),
        ),
    )


def history(connection, data):
    roles = set()
    for slug in SOURCES.values():
        registry = json.loads((BASE / "parameters" / (slug + ".json")).read_bytes())
        roles.update(registry["declaredRoles"])
        roles.update(registry["actualSqlRoles"])
    roles = sorted(roles)
    fields = ["row_no BIGINT", "epoch_us BIGINT"] + [
        '"' + role + '" ' + ("VARCHAR" if role == "occupancy_status" else "DOUBLE PRECISION")
        for role in roles
    ]
    connection.script("CREATE TEMP TABLE sr_history(" + ",".join(fields) + ")")
    values = []
    for index, tick in enumerate(data.ticks):
        row = [index, tick]
        for role in roles:
            value = data.columns[role][index] if role in data.columns else None
            row.append(value)
        values.append(tuple(row))
    connection.many(
        "INSERT INTO sr_history VALUES (" + ",".join(["%s"] * len(fields)) + ")", values
    )


def run(connection, backend, data):
    history(connection, data)
    parameters(connection, data)
    connection.script((BASE / "shared/physical.sql").read_text())
    if data.source != "SHORT-CYCLE":
        connection.script((BASE / "shared/proof.sql").read_text())
    connection.script((BASE / "rules" / (SOURCES[data.source] + ".sql")).read_text())
    if data.source != "SHORT-CYCLE":
        connection.script((BASE / "shared/elapsed.sql").read_text())
        name = "always-summary.sql" if data.source == "SCHED-247" else "schedule-summary.sql"
        connection.script((BASE / "shared" / name).read_text())
    rows = connection.execute(
        "SELECT row_no, raw, confirmed, sr_seconds(physical_us) AS held_seconds, "
        "sr_seconds(counted_us) AS counted_seconds FROM sr_series ORDER BY row_no"
    ).rows()
    summary = connection.execute("SELECT * FROM sr_summary").one()
    return rows, summary
