"""Owned lexical RESET/TRIM admission; no DB work, detector math, or identity encoding."""

from dataclasses import dataclass

from ..source_clock.utc import ClockError, reset_tick
from ..source_transport.json_values import TransportError, finite_number, pointer
from .parameters import parameters, poll_seconds

PROFILE = "openfdd-reset-trim-pg17.12-fixed-v1"
ROLES = frozenset(
    (
        "operating_status",
        "supply_fan_operating_status",
        "supply_fan_command",
        "discharge_air_temperature_setpoint",
        "outdoor_air_intake_temperature",
        "discharge_air_static_pressure",
        "discharge_air_static_pressure_reset_request_count",
        "discharge_air_temperature",
        "weather_service_air_temperature",
        "discharge_air_static_pressure_setpoint",
    )
)
REQUEST_COUNT = "discharge_air_static_pressure_reset_request_count"


class AdmissionError(ValueError):
    def __init__(self, code, path):
        self.code, self.path = code, path
        super().__init__(code)


@dataclass(frozen=True)
class Row:
    equipment: str
    timestamp: str
    tick: int
    values: dict
    row_id: int


def selected(request):
    fields = {"profile_id", "rule_id", "poll_seconds", "parameters", "history"}
    if type(request) is not dict or set(request) != fields:
        raise AdmissionError("shape", "")
    if request["profile_id"] != PROFILE:
        raise AdmissionError("profile", "/profile_id")
    rule = request["rule_id"]
    if type(rule) is not str or rule not in ("RESET-1", "TRIM-1"):
        raise AdmissionError("rule", "/rule_id")
    return rule


def admit(request, definitions, *, lexical=False):
    # Availability must run after selected() and before this function in the public API.
    rule = selected(request)
    poll_seconds(request["poll_seconds"], lexical=lexical)
    chosen = parameters(request["parameters"], definitions[rule], lexical=lexical)
    history = request["history"]
    if type(history) is not list:
        raise AdmissionError("shape", "/history")
    rows = []
    for index, row in enumerate(history):
        path = f"/history/{index}"
        if type(row) is not dict or set(row) != {"equipment_id", "timestamp_utc", "values"}:
            raise AdmissionError("shape", path)
        identity = row["equipment_id"]
        if type(identity) is not str or not identity:
            raise AdmissionError("equipment", path + "/equipment_id")
        # No trim, normalization, UTF-8 encoding, or new TEXT-materialization gate here.
        # Public lone-surrogate lexical policy is still an explicit unwired decision.
        try:
            tick = reset_tick(row["timestamp_utc"])
        except ClockError as error:
            raise AdmissionError("timestamp", path + "/timestamp_utc") from error
        source_values = row["values"]
        if type(source_values) is not dict:
            raise AdmissionError("shape", path + "/values")
        values = {}
        for role, raw in source_values.items():
            value_path = path + "/values/" + pointer(role)
            if role not in ROLES:
                raise AdmissionError("unknown_role", value_path)
            if raw is None:
                values[role] = None
                continue
            try:
                value = finite_number(raw, lexical=lexical)
            except TransportError as error:
                raise AdmissionError("role_number", value_path) from error
            if role == REQUEST_COUNT and value < 0:
                raise AdmissionError("request_count", value_path)
            values[role] = value
        rows.append(Row(identity, row["timestamp_utc"], tick, values, index))
    seen = set()
    for row in rows:
        identity = (row.equipment, row.tick)
        if identity in seen:
            raise AdmissionError("duplicate_timestamp", f"/history/{row.row_id}/timestamp_utc")
        seen.add(identity)
    return rule, chosen, rows
