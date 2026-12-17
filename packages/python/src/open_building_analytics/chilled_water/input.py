"""Preserve original row paths while admitting exact clocks, columns and binary64 cells."""

from dataclasses import dataclass
from math import isfinite

from .._chw1_candidate.input import ROLES
from ..openfdd_profile._codec import CodecError, parse_utc_microseconds
from .binding import Binding, closed, prepare as binding, source_identity
from .errors import PROFILE, RULE, ChilledWaterError


@dataclass(frozen=True)
class Row:
    source: str | None
    tick: int
    cells: dict[str, float | None]
    paths: dict[str, str]


@dataclass(frozen=True)
class Input:
    units: str
    batch: bool
    bindings: dict[str | None, Binding]
    rows: list[Row]


def finite(value, path):
    if type(value) not in (int, float):
        raise ChilledWaterError("numeric_cell", path, "Expected finite binary64 number or NULL.")
    try:
        number = float(value)
    except (OverflowError, ValueError) as error:
        raise ChilledWaterError(
            "numeric_cell", path, "Expected finite binary64 number or NULL."
        ) from error
    if not isfinite(number):
        raise ChilledWaterError("numeric_cell", path, "Expected finite binary64 number or NULL.")
    return number


def prepare(root):
    adapter = root.get("adapter")
    if adapter not in ("source-history-v1", "bound-series-v1"):
        raise ChilledWaterError("request_shape", "/adapter", "Unknown history adapter.")
    batch = adapter == "source-history-v1"
    fields = ("profileId", "ruleId", "adapter", "units", "parameterization")
    adapter_fields: tuple[str, ...] = (
        ("bindings", "rows") if batch else ("binding", "timestampUtc", "columns")
    )
    closed(
        root,
        fields + adapter_fields,
        "request_shape",
        "",
    )
    for name, identity in (("profileId", PROFILE), ("ruleId", RULE)):
        if type(root[name]) is not str or root[name] != identity:
            raise ChilledWaterError(
                "request_identity", "/" + name, "Payload identity differs from fixed named profile."
            )
    units = root["units"]
    if type(units) is not str or units not in ("source-units-v1", "canonical-si-v1"):
        raise ChilledWaterError("request_shape", "/units", "Expected explicit unit context.")
    bindings = {}
    if batch:
        if type(root["bindings"]) is not list:
            raise ChilledWaterError("binding", "/bindings", "Expected per-key binding array.")
        for i, value in enumerate(root["bindings"]):
            path = f"/bindings/{i}"
            selected = binding(value, units, path)
            if selected.source in bindings:
                raise ChilledWaterError(
                    "binding", path + "/sourceEquipmentId", "Duplicate source binding key."
                )
            bindings[selected.source] = selected
        source_rows = root["rows"]
        if type(source_rows) is not list:
            raise ChilledWaterError("columns", "/rows", "Expected source row array.")
    else:
        selected = binding(root["binding"], units, "/binding")
        bindings[selected.source] = selected
        columns = closed(root["columns"], ROLES, "columns", "/columns")
        clocks = root["timestampUtc"]
        if type(clocks) is not list:
            raise ChilledWaterError("timestamp", "/timestampUtc", "Expected exact UTC clock array.")
        for role in ROLES:
            if type(columns[role]) is not list or len(columns[role]) != len(clocks):
                raise ChilledWaterError(
                    "columns", "/columns/" + role, "Expected equal-length explicit source column."
                )
        source_rows = [
            {
                "equipment_id": selected.source,
                "timestamp_utc": token,
                **{role: columns[role][i] for role in ROLES},
            }
            for i, token in enumerate(clocks)
        ]
    rows, seen = [], set()
    previous = None
    for i, value in enumerate(source_rows):
        row_path = f"/rows/{i}"
        if batch:
            closed(value, ("equipment_id", "timestamp_utc", *ROLES), "columns", row_path)
        source = source_identity(value["equipment_id"], row_path + "/equipment_id")
        if source not in bindings:
            raise ChilledWaterError(
                "binding", row_path + "/equipment_id", "No explicit qualification for source key."
            )
        time_path = row_path + "/timestamp_utc" if batch else f"/timestampUtc/{i}"
        try:
            tick = parse_utc_microseconds(value["timestamp_utc"])
        except CodecError as error:
            raise ChilledWaterError("timestamp", time_path, str(error)) from error
        if (source, tick) in seen or (not batch and previous is not None and tick <= previous):
            raise ChilledWaterError(
                "timestamp", time_path, "Expected unique source clocks and increasing bound series."
            )
        previous = tick
        seen.add((source, tick))
        cells, paths = {}, {}
        for j, role in enumerate(ROLES):
            path = row_path + "/" + role if batch else f"/columns/{role}/{i}"
            number = None if value[role] is None else finite(value[role], path)
            if number is not None and not bindings[source].bound[j]:
                raise ChilledWaterError(
                    "columns", path, "Explicitly unbound role must contain NULL."
                )
            cells[role], paths[role] = number, path
        rows.append(Row(source, tick, cells, paths))
    return Input(units, batch, bindings, rows)
