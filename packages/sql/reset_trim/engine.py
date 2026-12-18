"""Native RESET/TRIM orchestration; host owns transport/nesting, not detector arithmetic."""

import json
from pathlib import Path

from ..source_transport import diagnostics
from ..source_transport.literals import coefficient_scale, render
from ..source_transport.native import connect
from . import output
from .admission import ROLES
from .identities import intern

BASE = Path(__file__).parent
NUMERIC = BASE.parent / "source_numeric"


class SourceExecutionError(ValueError):
    code, path, sqlstate = "source_execution_error", "/history", "22003"


def definitions():
    result = {}
    for rule in ("RESET-1", "TRIM-1"):
        record = json.loads((BASE / "resources" / (rule.lower() + ".json")).read_text())
        result[rule] = {p["name"]: p for p in record["parameters"]}
    return result


def _file(connection, path):
    connection.script(path.read_text(encoding="utf-8"))


def _install(connection):
    if connection.backend == "postgres":
        for name in (
            "postgres-parts.sql",
            "postgres-underflow.sql",
            "postgres-overflow.sql",
            "postgres-operations.sql",
        ):
            _file(connection, NUMERIC / "ieee" / name)
        _file(connection, NUMERIC / "postgres-interface.sql")
    else:
        _file(connection, NUMERIC / "ieee" / "duckdb.sql")
        for name in (
            "duckdb-decimal-parts.sql",
            "duckdb-numeric-divide.sql",
            "duckdb-interface.sql",
        ):
            _file(connection, NUMERIC / name)


def _parameters(connection, rule, params):
    connection.script("CREATE TEMP TABLE src_parameter_seed(id TEXT, seed DOUBLE PRECISION);")
    connection.many(
        "INSERT INTO src_parameter_seed VALUES (%s,%s)", [("confirmation", params["confirm_min"])]
    )
    _file(connection, NUMERIC / (connection.backend + "-parameters.sql"))
    row = connection.execute(
        "SELECT seed,reset_seconds,reset_wire_error FROM parameter_results"
    ).one()
    if row["reset_wire_error"]:
        raise RuntimeError("Bounded RESET/TRIM confirmation overflowed unexpectedly")
    confirm_text = render(row["reset_seconds"])
    slope = None
    if rule == "RESET-1":
        literal = render(float(params["reset_slope"]))
        sign, coefficient, scale = coefficient_scale(literal)
        if sign != 1:
            raise RuntimeError("Admitted slope is not positive")
        cast = "numeric" if connection.backend == "postgres" else "HUGEINT"
        value = connection.execute(
            f"SELECT CAST(sn_divide_text(CAST(%s AS {cast}),%s,1000,1) "
            "AS DOUBLE PRECISION) AS value",
            (coefficient, scale),
        ).one()
        slope = value["value"]
    columns = (
        "require_run_proof",
        "reset_oat_ref",
        "reset_sat_at_ref",
        "reset_err",
        "duct_hi",
        "request_lo",
    )
    connection.script(
        "CREATE TEMP TABLE rt_parameters(confirm_text TEXT,fan_on_min DOUBLE PRECISION,"
        "slope_double DOUBLE PRECISION," + ",".join(c + " DOUBLE PRECISION" for c in columns) + ");"
    )
    values = (confirm_text, 0.05, slope, *(params.get(name) for name in columns))
    connection.many(
        "INSERT INTO rt_parameters VALUES (" + ",".join(["%s"] * len(values)) + ")", [values]
    )
    diagnostics.event(
        "reset-trim-native-parameters",
        {"seedAndEffective": row, "confirmText": confirm_text, "slopeDouble": slope},
    )


def run(rule, params, rows, backend, dsn):
    # Complete admission and public metadata availability are required before this call.
    identities = intern([row.equipment for row in rows])
    if diagnostics._STREAM is not None:
        diagnostics.event(
            "reset-trim-admitted-transport",
            [
                {
                    "rowId": row.row_id,
                    "equipment": row.equipment,
                    "timestamp": row.timestamp,
                    "tick": row.tick,
                    "values": row.values,
                }
                for row in rows
            ],
        )
    roles = tuple(sorted(ROLES))  # Static SQL column layout only, not sample ordering.
    with connect(backend, dsn) as connection:
        _install(connection)
        _parameters(connection, rule, params)
        connection.script(
            "CREATE TEMP TABLE rt_history(partition_id INTEGER,row_id BIGINT,tick BIGINT,"
            + ",".join(name + " DOUBLE PRECISION" for name in roles)
            + ");"
        )
        width = 3 + len(roles)
        connection.many(
            "INSERT INTO rt_history VALUES (" + ",".join(["%s"] * width) + ")",
            [
                (identity, row.row_id, row.tick, *(row.values.get(name) for name in roles))
                for identity, row in zip(identities.partition_ids, rows, strict=True)
            ],
        )
        if diagnostics._STREAM is not None:
            connection.execute("SELECT * FROM rt_history ORDER BY row_id").rows()
        _file(connection, BASE / "rules" / (rule.lower() + ".sql"))
        if rule == "RESET-1":
            arithmetic = connection.execute(
                "SELECT row_id,deviation,product,expected,signed_error,range_error "
                "FROM rt_arithmetic ORDER BY row_id"
            ).rows()
            if any(row["range_error"] for row in arithmetic):
                raise SourceExecutionError("Selected RESET arithmetic is outside float8 range")
        _file(connection, BASE / "shared" / "fold.sql")
        _file(connection, BASE / "shared" / "totals.sql")
        _file(connection, NUMERIC / "summary.sql")
        timeline = connection.execute("SELECT * FROM rt_timeline ORDER BY row_id").rows()
        summary = connection.execute("SELECT * FROM source_summary ORDER BY partition_id").rows()
        return output.result(timeline, summary, rows, identities)
