"""Closed parameter, physical binding, and exact input boundaries."""

from collections.abc import Mapping
from datetime import datetime, timedelta
import json
from pathlib import Path
from typing import cast

import pandas as pd

from .primitives.clock import microseconds_from_float, parse_utc_microseconds
from .primitives.errors import CodecError
from .primitives.literals import confirmation_wire, finite_number

CONFIG = json.loads(Path(__file__).with_name("config.json").read_text())
WEB = ("weather_service_air_temperature", "weather_service_air_dew_point_temperature")


class CandidateError(ValueError):
    def __init__(self, code, message, path="", sqlstate=None):
        super().__init__(message)
        self.code, self.path, self.sqlstate = code, path, sqlstate


def escape(value):
    return str(value).replace("~", "~0").replace("/", "~1")


def fail(code, path, message="Invalid value"):
    raise CandidateError(code, message, path)


def parameters(config, supplied):
    if supplied is None:
        supplied = {}
    if not isinstance(supplied, Mapping):
        fail("invalid_parameter", "/params")
    definitions = dict(config["parameters"])
    timer = definitions.pop("confirm_min")
    definitions["confirmationSeconds"] = {k: v * 60 for k, v in timer.items()}
    definitions["pollSeconds"] = {"min": 1, "max": 86400, "default": 300}
    for key in supplied:
        if key not in definitions and key != "require_operational_gate":
            fail("invalid_parameter", "/params/" + escape(key))
    result: dict[str, float] = {}
    for key, definition in definitions.items():
        value = supplied.get(key, definition["default"])
        if key == "require_run_proof" and key not in supplied:
            value = supplied.get("require_operational_gate", value)
        try:
            value = finite_number(value)
        except CodecError:
            fail("invalid_parameter", "/params/" + key)
        if not definition["min"] <= value <= definition["max"]:
            fail("invalid_parameter", "/params/" + key)
        result[key] = cast(float, value)
    try:
        timer = confirmation_wire(result["confirmationSeconds"]).literal
    except CodecError:
        fail("invalid_parameter", "/params/confirmationSeconds")
    return result, timer


def meaningful(value):
    return isinstance(value, str) and bool(value.strip())


def exact_mapping(value, fields, path):
    if not isinstance(value, Mapping) or set(value) != set(fields):
        fail("invalid_binding", path)


def binding(rule, config, value, weather):
    path = "/economizerBinding"
    fields = {"equipmentId", "sourceRoleColumns", "resolvedProofProvenance"}
    if rule in (3, 6):
        fields.add("weatherAssociation")
    elif weather is not None:
        fail("invalid_binding", "/weather")
    if rule == 5:
        fields.add("preheatCoilBinding")
    exact_mapping(value, fields, path)
    if not meaningful(value["equipmentId"]):
        fail("invalid_binding", path + "/equipmentId")
    proof = value["resolvedProofProvenance"]
    exact_mapping(proof, {"role", "basis"}, path + "/resolvedProofProvenance")
    if (
        not isinstance(proof["role"], str)
        or proof["role"] != "operating_status"
        or not meaningful(proof["basis"])
    ):
        fail("invalid_binding", path + "/resolvedProofProvenance")
    if rule in (3, 6):
        assoc = value["weatherAssociation"]
        exact_mapping(
            assoc, {"siteId", "historyEquipmentId", "source"}, path + "/weatherAssociation"
        )
        if (
            not all(meaningful(v) for v in assoc.values())
            or assoc["historyEquipmentId"] != value["equipmentId"]
        ):
            fail("invalid_binding", path + "/weatherAssociation")
    if rule == 5:
        coil = value["preheatCoilBinding"]
        exact_mapping(
            coil,
            {
                "coilId",
                "heatingCommandRole",
                "leavingAirTemperatureRole",
                "sameCoil",
                "evidenceRef",
            },
            path + "/preheatCoilBinding",
        )
        if (
            not meaningful(coil["coilId"])
            or not meaningful(coil["evidenceRef"])
            or coil["sameCoil"] is not True
            or not isinstance(coil["heatingCommandRole"], str)
            or coil["heatingCommandRole"] != "heating_valve_position_command"
            or not isinstance(coil["leavingAirTemperatureRole"], str)
            or coil["leavingAirTemperatureRole"] != "preheat_heating_coil_outlet_air_temperature"
        ):
            fail("invalid_binding", path + "/preheatCoilBinding")
    roles = value["sourceRoleColumns"]
    allowed = set(config["required"]) | set(config["optional"])
    if not isinstance(roles, Mapping):
        fail("invalid_binding", path + "/sourceRoleColumns")
    for key, column in roles.items():
        if key not in allowed or not isinstance(column, str) or column != key:
            fail("invalid_binding", path + "/sourceRoleColumns/" + escape(key))
    for key in config["required"]:
        if key not in roles:
            fail("invalid_binding", path + "/sourceRoleColumns/" + key)
    return value


def cell(value):
    try:
        return finite_number(value)
    except CodecError:
        return None


def clock(value, path):
    try:
        if isinstance(value, str):
            return parse_utc_microseconds(value)
        if isinstance(value, datetime):
            if value.tzinfo is None or value.utcoffset() != timedelta(0):
                fail("invalid_timestamp", path)
            if isinstance(value, pd.Timestamp) and value.nanosecond:
                fail("invalid_timestamp", path)
            return parse_utc_microseconds(value.isoformat())
        return microseconds_from_float(value)
    except (CodecError, ValueError, OverflowError):
        fail("invalid_timestamp", path)


def frame_shape(frame, path):
    if (
        not isinstance(frame, pd.DataFrame)
        or isinstance(frame.columns, pd.MultiIndex)
        or not frame.columns.is_unique
    ):
        fail("invalid_input", path)


def history(frame, bound, config):
    frame_shape(frame, "/input")
    roles = bound["sourceRoleColumns"]
    for key in roles:
        if key not in frame.columns:
            fail("invalid_binding", "/economizerBinding/sourceRoleColumns/" + escape(key))
    if "equipment_id" in frame.columns:
        for value in frame["equipment_id"].tolist():
            if not isinstance(value, str) or value != bound["equipmentId"]:
                fail("invalid_binding", "/economizerBinding/equipmentId")
    ticks = []
    for i, value in enumerate(frame.index):
        tick = clock(value, f"/timestamps/{i}")
        if ticks and tick <= ticks[-1]:
            fail("invalid_timestamp", f"/timestamps/{i}")
        ticks.append(tick)
    columns = {}
    for role in set(config["required"]) | set(config["optional"]):
        columns[role] = (
            [cell(v) for v in frame[role].tolist()] if role in roles else [None] * len(ticks)
        )
    return ticks, columns


def weather_frame(frame):
    if frame is None:
        return {}, {}
    frame_shape(frame, "/weather")
    ticks = [clock(v, f"/weather/timestamps/{i}") for i, v in enumerate(frame.index)]
    points = []
    for role in WEB:
        reduced = {}
        if role in frame.columns:
            for tick, raw in zip(ticks, frame[role].tolist()):
                value = cell(raw)
                if value is not None:
                    reduced[tick] = max(value, reduced.get(tick, value))
        points.append(reduced)
    return tuple(points)
