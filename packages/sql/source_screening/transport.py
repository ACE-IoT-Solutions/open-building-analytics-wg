"""Typed plain-column transport and source parameter compilation; no detector evaluation."""

import csv
from datetime import datetime, timedelta, timezone
import math
from numbers import Real
import re

from .binding import ScreeningSQLError as Error
from .codec.clock import parse_utc_microseconds, microseconds_from_float
from .codec.errors import CodecError
from .codec.literals import confirmation_wire, finite_number

ASCII = re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?\Z", re.ASCII)
EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)


def pointer(prefix, name):
    return prefix + "/" + str(name).replace("~", "~0").replace("/", "~1")


def parameters(rule, overrides):
    if overrides is None:
        overrides = {}
    if type(overrides) is not dict:
        raise Error("invalid_parameter", "Expected a parameter mapping", "/params")
    declared = {entry["name"]: entry for entry in rule["parameters"]}
    for name in overrides:
        if name not in declared:
            raise Error(
                "invalid_parameter", "Unknown canonical parameter", pointer("/params", name)
            )
    selected = {}
    for name, entry in declared.items():
        try:
            value = finite_number(overrides.get(name, entry["default"]))
            if not entry["min"] <= value <= entry["max"]:
                raise CodecError("bounds", "Parameter outside declared bounds")
            selected[name] = value
        except CodecError as error:
            raise Error("invalid_parameter", str(error), "/params/" + name) from error
    try:
        wire = confirmation_wire(selected["confirmationSeconds"])
    except CodecError as error:
        raise Error("invalid_parameter", str(error), "/params/confirmationSeconds") from error
    result = {entry["sourceWireKey"]: selected[entry["name"]] for entry in rule["wireParameters"]}
    result["confirm_min"] = wire.minutes
    return result, selected["pollSeconds"]


def binding(rule, value):
    fields = {"equipmentId", "sourceRoleColumns", "resolvedProofProvenance"}
    if type(value) is dict:
        for name in value:
            if name not in fields:
                raise Error(
                    "invalid_binding",
                    "Unknown screening binding field",
                    pointer("/screeningBinding", name),
                )
    if type(value) is not dict or set(value) != {
        "equipmentId",
        "sourceRoleColumns",
        "resolvedProofProvenance",
    }:
        raise Error(
            "invalid_binding", "Expected exact explicit screening binding", "/screeningBinding"
        )
    for name in ["equipmentId", "resolvedProofProvenance"]:
        if type(value[name]) is not str or not value[name].strip():
            raise Error(
                "invalid_binding", "Expected explicit nonempty binding", "/screeningBinding/" + name
            )
    required = {r["name"] for r in rule["roles"]["required"]}
    allowed = required | {r["name"] for r in rule["roles"]["optional"]}
    mapping = value["sourceRoleColumns"]
    if (
        type(mapping) is not dict
        or not required <= set(mapping) <= allowed
        or any(type(k) is not str or type(v) is not str or k != v for k, v in mapping.items())
    ):
        raise Error(
            "invalid_binding",
            "Required identity role bindings differ",
            "/screeningBinding/sourceRoleColumns",
        )
    return value


def number(value):
    if isinstance(value, bool) or not isinstance(value, Real):
        return None
    try:
        result = float(value)
        return result if math.isfinite(result) else None
    except (ValueError, OverflowError):
        return None


def inputs(rule, stamps, columns, bound):
    if not isinstance(stamps, (list, tuple)) or type(columns) is not dict:
        raise Error("invalid_input", "Expected clock array and column object", "/columns")
    if any(type(name) is not str or not name for name in columns):
        raise Error("invalid_input", "Expected nonempty column names", "/columns")
    for name in bound["sourceRoleColumns"]:
        if name not in columns:
            raise Error("missing_column", "Bound column absent", pointer("/columns", name))
    for name, values in columns.items():
        if not isinstance(values, (list, tuple)) or len(values) != len(stamps):
            raise Error(
                "length_mismatch", "Column length differs from clock", pointer("/columns", name)
            )
    if any(
        type(v) is not str or v != bound["equipmentId"] for v in columns.get("equipment_id", [])
    ):
        raise Error(
            "invalid_input",
            "Equipment labels differ from explicit binding",
            "/columns/equipment_id",
        )
    ticks, dates = [], []
    for i, stamp in enumerate(stamps):
        try:
            tick = (
                parse_utc_microseconds(stamp)
                if type(stamp) is str
                else microseconds_from_float(stamp)
            )
            date = EPOCH + timedelta(microseconds=tick)
        except (CodecError, OverflowError) as error:
            code = getattr(error, "code", "invalid_timestamp")
            raise Error(
                "invalid_timestamp" if code == "invalid_number" else code,
                str(error),
                f"/rows/{i}/timestamp_utc",
            ) from error
        if ticks and tick <= ticks[-1]:
            raise Error("invalid_timestamp", "Clock must strictly increase", f"/rows/{i}")
        ticks.append(tick)
        dates.append(date)
    roles = [r["name"] for group in ["required", "optional"] for r in rule["roles"][group]]
    rows = [
        (
            bound["equipmentId"],
            date,
            *(
                number(columns[name][i]) if name in bound["sourceRoleColumns"] else None
                for name in roles
            ),
        )
        for i, date in enumerate(dates)
    ]
    return roles, rows


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as handle:
        reader = csv.reader(handle)
        header = next(reader, [])
        if (
            not header
            or len(set(header)) != len(header)
            or "timestamp_utc" not in header
            or any(not n for n in header)
        ):
            raise Error("invalid_input", "Expected unique headers and timestamp_utc", "/columns")
        rows = list(reader)
    for i, row in enumerate(rows):
        if len(row) != len(header):
            raise Error("invalid_input", "CSV row width differs", f"/rows/{i}")
    stamps = [row[header.index("timestamp_utc")] for row in rows]
    cols = {
        name: [
            row[i]
            if name == "equipment_id"
            else number(float(row[i].strip()))
            if ASCII.fullmatch(row[i].strip())
            else None
            for row in rows
        ]
        for i, name in enumerate(header)
        if name != "timestamp_utc"
    }
    return stamps, cols
