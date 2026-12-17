"""Admit the plain APAR frame and materialize bound values, without screening."""

from .clock import admit
from .values import fail, numeric, object_keys, pointer

SENSOR_COLUMNS = {
    "supply_temperature": "discharge_air_temperature",
    "mixed_temperature": "mixed_air_temperature",
    "outdoor_temperature": "outdoor_air_intake_temperature",
    "return_temperature": "return_air_temperature",
    "supply_target": "discharge_air_temperature_setpoint",
    "changeover_temperature": "apar_economizer_changeover_temperature",
}
INPUT_COLUMNS = (
    "source_row",
    "unix_seconds",
    "occupied_value",
    "supplied_mode",
    "heating_command",
    "cooling_command",
    "mixing_command",
    "minimum_command",
    *SENSOR_COLUMNS,
)


def required_columns(rule, binding):
    required = {binding["occupancyColumn"]}
    for definition in rule["operands"].values():
        if definition["stage"] in ("EWMA", "current-setting"):
            required.add(definition["role"])
    for owner in (binding["commands"], binding["mode"]):
        for name in ("heatingColumn", "coolingColumn", "mixingColumn", "column"):
            if name in owner:
                required.add(owner[name])
        minimum = owner.get("minimumMixingCommand", {})
        if "column" in minimum:
            required.add(minimum["column"])
    return required


def materialize(frame, rule, binding, *, clock_kind="numeric", lexical=False):
    object_keys(frame, ("timestamps", "columns"), (), "", code="invalid_input")
    timestamps, columns = frame["timestamps"], frame["columns"]
    if type(timestamps) is not list or type(columns) is not dict:
        fail("", "Require timestamps array and columns object", "invalid_input")
    if any(type(name) is not str for name in columns):
        fail("/columns", "Column names must be strings", "invalid_input")
    for name, values in columns.items():
        if type(values) is not list or len(values) != len(timestamps):
            fail(
                pointer("/columns", name),
                "Column length differs from clock",
                "invalid_input",
            )
    for name in sorted(required_columns(rule, binding) - columns.keys()):
        fail(pointer("/columns", name), "Bound column absent", "missing_column")
    if "equipment_id" in columns:
        labels = columns["equipment_id"]
        if any(type(label) is not str or label != binding["equipmentId"] for label in labels):
            same_literal = labels and type(labels[0]) is str and bool(labels[0])
            same_literal = same_literal and all(
                type(label) is str and label == labels[0] for label in labels
            )
            fail(
                "/columns/equipment_id",
                "Every label must equal declared hardware ID",
                "equipment_identity_mismatch" if same_literal else "mixed_equipment",
            )
    times = admit(timestamps, kind=clock_kind, lexical=lexical)
    mode = binding["mode"]
    # Derived sources own classifier and overlapping predicate commands; supplied
    # context owns no commands, so predicate commands are independently explicit.
    commands = mode if mode["kind"] == "derived" else binding["commands"]

    def cell(column, row):
        values = columns.get(column)
        return numeric(values[row], lexical=lexical) if values is not None else None

    data = []
    for row, now in enumerate(times):
        endpoint = commands.get("minimumMixingCommand", {})
        minimum = (
            numeric(endpoint["constant"], lexical=lexical)
            if "constant" in endpoint
            else cell(endpoint.get("column"), row)
        )
        data.append(
            (
                row,
                now,
                cell(binding["occupancyColumn"], row),
                cell(mode.get("column"), row),
                cell(commands.get("heatingColumn"), row),
                cell(commands.get("coolingColumn"), row),
                cell(commands.get("mixingColumn"), row),
                minimum,
                *(cell(column, row) for column in SENSOR_COLUMNS.values()),
            )
        )
    return times, data
