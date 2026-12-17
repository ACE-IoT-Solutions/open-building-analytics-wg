"""Backend plumbing; APAR screening executes only the handwritten SQL stages."""

from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

from .frame import INPUT_COLUMNS

BASE = Path(__file__).parent
PARAMETERS = {
    "eh": "heatingTolerance",
    "ec": "coolingTolerance",
    "ed": "damperTolerance",
    "weight": "smoothingWeight",
    "occupancy_delay": "occupancyDelaySeconds",
    "mode_delay": "modeDelaySeconds",
    "rule_delay": "ruleDelaySeconds",
    "et": "temperatureAllowance",
    "fs": "supplyFanRise",
    "fr": "returnFanRise",
    "delta_min": "minimumTemperatureDifference",
    "ef": "fractionAllowance",
    "fmin": "minimumOutdoorFraction",
    "maximum_transitions": "maximumTransitionsPerHour",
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


def relation(connection, backend, name, names, kinds, data):
    """Identifiers originate exclusively in this module's static declarations."""
    ddl = ", ".join(f"{key} {kind}" for key, kind in zip(names, kinds, strict=True))
    connection.execute(f"CREATE TEMP TABLE {name} ({ddl})")
    if not data:
        return
    marker = "%s" if backend == "postgres" else "?"
    statement = f"INSERT INTO {name} VALUES ({', '.join([marker] * len(names))})"
    cursor = connection.cursor() if backend == "postgres" else connection
    try:
        cursor.executemany(statement, data)
    finally:
        if backend == "postgres":
            cursor.close()


def install(connection, backend):
    names = (
        ("duckdb",)
        if backend == "duckdb"
        else (
            "postgres-parts",
            "postgres-underflow",
            "postgres-overflow",
            "postgres-operations",
        )
    )
    for name in names:
        connection.execute((BASE / "_primitives" / (name + ".sql")).read_text())


def load(connection, backend, rule, binding, params, data):
    relation(
        connection,
        backend,
        "apar_input",
        INPUT_COLUMNS,
        ("BIGINT", *("DOUBLE PRECISION",) * (len(INPUT_COLUMNS) - 1)),
        data,
    )
    relation(
        connection,
        backend,
        "apar_params",
        ("rule_number", "context_kind", *PARAMETERS),
        ("INTEGER", "TEXT", *("DOUBLE PRECISION",) * len(PARAMETERS)),
        [
            (
                rule["ruleNumber"],
                binding["mode"]["kind"],
                *(params.get(name) for name in PARAMETERS.values()),
            )
        ],
    )
    relation(
        connection,
        backend,
        "apar_allowed_modes",
        ("mode",),
        ("INTEGER",),
        [(mode,) for mode in rule["allowedModes"]],
    )
    relation(
        connection,
        backend,
        "apar_bank_roles",
        ("symbol",),
        ("TEXT",),
        [
            (symbol,)
            for symbol, definition in rule["operands"].items()
            if definition["stage"] in ("EWMA", "normalized-EWMA")
        ],
    )


def run(connection, backend, rule, binding, params, data):
    load(connection, backend, rule, binding, params, data)
    for name in ("context", "clocks", "banks", "eligibility"):
        connection.execute((BASE / "fold" / (name + ".sql")).read_text())
    connection.execute((BASE / "rules" / f"r{rule['ruleNumber']:02}.sql").read_text())
    for name in ("assessment", "summary", "diagnostics"):
        connection.execute((BASE / "fold" / (name + ".sql")).read_text())


def rows(connection, query) -> list[dict[str, Any]]:
    if hasattr(connection, "adapters"):
        with connection.cursor(binary=True) as cursor:
            cursor.execute(query)
            names = [field[0] for field in cursor.description]
            return [dict(zip(names, row, strict=True)) for row in cursor.fetchall()]
    cursor = connection.execute(query)
    names = [field[0] for field in cursor.description]
    return [dict(zip(names, row, strict=True)) for row in cursor.fetchall()]
