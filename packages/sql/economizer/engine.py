"""Native ECON SQL orchestration; all predicates/windows/counters remain engine-owned."""

import json
from pathlib import Path

from ..source_numeric.install import install, resource
from ..source_transport import diagnostics
from ..source_transport.literals import render
from ..source_transport.native import connect
from . import output

BASE = Path(__file__).parent
NUMERIC = BASE.parent / "source_numeric"
ROLES = (
    "operating_status",
    "supply_fan_operating_status",
    "supply_fan_command",
    "outdoor_air_intake_damper_position_command",
    "outdoor_air_intake_temperature",
    "return_air_temperature",
    "mixed_air_temperature",
    "cooling_valve_position_command",
    "heating_valve_position_command",
    "preheat_heating_coil_outlet_air_temperature",
    "discharge_air_temperature_setpoint",
    "outdoor_air_intake_minimum",
    "weather_service_air_temperature",
    "weather_service_air_dew_point_temperature",
)
WEB = ("weather_service_air_temperature", "weather_service_air_dew_point_temperature")


class SourceExecutionError(ValueError):
    code, path, sqlstate = "source_execution_error", "", "22003"


def definitions():
    registry = json.loads((BASE / "resources" / "registry.json").read_text())
    return {r["cardId"]: r for r in registry["rules"]}


def _parameters(connection, rule_id, params):
    connection.script("CREATE TEMP TABLE src_parameter_seed(id TEXT,seed DOUBLE PRECISION);")
    connection.many(
        "INSERT INTO src_parameter_seed VALUES (%s,%s)",
        [("confirmation", params["confirmationSeconds"])],
    )
    resource(connection, NUMERIC / (connection.backend + "-parameters.sql"))
    row = connection.execute(
        "SELECT seed,minutes,econ_seconds,econ_wire_error FROM parameter_results"
    ).one()
    if row["econ_wire_error"]:
        # Early parameter admission is supposed to catch the nonzero wire-to-zero case.
        raise RuntimeError("ECON wire admission and native arithmetic disagree")
    confirm_text = render(row["econ_seconds"])
    startup = connection.execute(
        "SELECT greatest(1,ceil(oba_fcu_primitive.op_div(600::DOUBLE PRECISION,"
        "CAST(%s AS DOUBLE PRECISION)))) AS rows",
        (params["pollSeconds"],),
    ).one()["rows"]
    projection = json.loads((BASE / "PARAMETER-PROJECTION.json").read_text())["rules"]
    names = tuple(sorted({name for mapping in projection.values() for name in mapping}))
    connection.script(
        "CREATE TEMP TABLE ec_parameters(rule_number INTEGER,confirm_text TEXT,"
        "require_run_proof DOUBLE PRECISION,fan_on_min DOUBLE PRECISION,"
        "startup_rows DOUBLE PRECISION," + ",".join(n + " DOUBLE PRECISION" for n in names) + ");"
    )
    aliases = projection[rule_id]
    values = (
        int(rule_id.rsplit("-", 1)[1]),
        confirm_text,
        params["require_run_proof"],
        0.05,
        startup,
        *(params[aliases[name]] if name in aliases else None for name in names),
    )
    connection.many(
        "INSERT INTO ec_parameters VALUES (" + ",".join(["%s"] * len(values)) + ")", [values]
    )
    diagnostics.event(
        "economizer-native-parameters",
        {"confirmation": row, "confirmText": confirm_text, "startupRows": startup},
    )


def run(rule_id, params, ticks, columns, weather_ticks, weather_columns, backend, dsn):
    # Binding, frame shape, required-role membership and clocks must already be admitted.
    if diagnostics._STREAM is not None:
        diagnostics.event(
            "economizer-admitted-transport",
            {
                "ticks": ticks,
                "columns": columns,
                "weatherTicks": weather_ticks,
                "weatherColumns": weather_columns,
            },
        )
    with connect(backend, dsn) as connection:
        install(connection)
        _parameters(connection, rule_id, params)
        connection.script(
            "CREATE TEMP TABLE ec_history(row_id BIGINT,tick BIGINT,"
            + ",".join(n + " DOUBLE PRECISION" for n in ROLES)
            + ");"
        )
        connection.many(
            "INSERT INTO ec_history VALUES (" + ",".join(["%s"] * (2 + len(ROLES))) + ")",
            [
                (i, tick, *(columns[name][i] if name in columns else None for name in ROLES))
                for i, tick in enumerate(ticks)
            ],
        )
        connection.script(
            "CREATE TEMP TABLE ec_weather(tick BIGINT,"
            + ",".join(n + " DOUBLE PRECISION" for n in WEB)
            + ");"
        )
        connection.many(
            "INSERT INTO ec_weather VALUES (%s,%s,%s)",
            [
                (
                    tick,
                    *(
                        weather_columns[name][i] if name in weather_columns else None
                        for name in WEB
                    ),
                )
                for i, tick in enumerate(weather_ticks)
            ],
        )
        if diagnostics._STREAM is not None:
            connection.execute("SELECT * FROM ec_history ORDER BY row_id").rows()
            connection.execute("SELECT * FROM ec_weather ORDER BY tick").rows()
        resource(connection, BASE / "shared" / "weather.sql")
        resource(connection, BASE / "shared" / "gates.sql")
        slug = rule_id.removeprefix("openfdd.")
        resource(connection, BASE / "rules" / (slug + ".sql"))
        observations = connection.execute("SELECT * FROM ec_raw ORDER BY row_id").rows()
        if any(row["range_error"] for row in observations):
            raise SourceExecutionError("Selected ECON arithmetic is outside float8 range")
        resource(connection, BASE / "shared" / "fold.sql")
        resource(connection, BASE / "shared" / "totals.sql")
        resource(connection, NUMERIC / "summary.sql")
        timeline = connection.execute(
            "SELECT row_id,raw_fault,confirmed FROM ec_confirmed ORDER BY row_id"
        ).rows()
        common = connection.execute("SELECT * FROM ec_common").one()
        source = connection.execute("SELECT * FROM source_summary").rows()
        return output.result(timeline, common, source, len(ticks))
