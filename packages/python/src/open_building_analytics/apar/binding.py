"""Fail-closed APAR configuration and typed input boundaries."""

from copy import deepcopy
from typing import NoReturn

import pandas as pd

from ..cards import describe
from .context import APARError, CLASSIFIER, POLICY, scalar
from .predicates import ROLES, SIGNALS


def fail(path: str, message: str, code: str = "invalid_configuration") -> NoReturn:
    raise APARError(code, path, message)


def pointer_segment(value):
    return str(value).replace("~", "~0").replace("/", "~1")


def object_keys(value, required, optional, path):
    if not isinstance(value, dict):
        fail(path, "expected object")
    if any(not isinstance(key, str) for key in value):
        fail(path, "object keys must be strings")
    for key in sorted(set(required) - value.keys()):
        fail(f"{path}/{pointer_segment(key)}", "required field missing")
    for key in sorted(value.keys() - set(required) - set(optional)):
        fail(f"{path}/{pointer_segment(key)}", "unknown field")


def column(value, path):
    if not isinstance(value, str) or not value:
        fail(path, "expected nonempty column name")


def endpoint(value, path):
    if not isinstance(value, dict) or set(value) not in ({"constant"}, {"column"}):
        fail(path, "exactly one constant or column source required")
    if "column" in value:
        column(value["column"], path + "/column")
    elif scalar(value["constant"]) is None or not 0 <= value["constant"] < 100:
        fail(path, "constant minimum must be finite and in [0,100)")


def tolerance(value, expected, path):
    object_keys(value, ["heating", "cooling", "mixing"], [], path)
    for name in expected:
        number = scalar(value[name])
        if number is None or not 0 <= number < 0.5 or number != expected[name]:
            fail(f"{path}/{name}", "exact finite resolved classification tolerance required")


def resolve(card, overrides, binding):
    if not isinstance(card, dict) or not isinstance(card.get("id"), str):
        fail("/card", "known trusted APAR card required")
    try:
        trusted = describe(card["id"])
    except KeyError as error:
        raise APARError("invalid_configuration", "/card/id", "unknown APAR rule") from error
    selection = trusted["pipeline"].get("apar", {})
    if not selection or selection.get("policyId") != POLICY or card != trusted:
        fail("/card", "caller metadata must equal trusted APAR definition")
    number = selection["ruleNumber"]
    if type(number) is not int or number not in SIGNALS or trusted["id"] != f"apar.r{number:02}":
        fail("/card", "unknown APAR rule contract")
    definitions = {p["name"]: p for p in trusted["parameters"]}
    params = {name: float(p["default"]) for name, p in definitions.items()}
    if overrides is not None and not isinstance(overrides, dict):
        fail("/parameters", "expected object")
    for name, value in (overrides or {}).items():
        if name not in definitions:
            fail(f"/parameters/{pointer_segment(name)}", "unknown parameter")
        number_value = scalar(value)
        p = definitions[name]
        if number_value is None or not p["min"] <= number_value <= p["max"]:
            raise APARError(
                "invalid_configuration",
                f"/parameters/{name}",
                "finite numeric value outside domain",
            )
        params[name] = number_value
    object_keys(
        binding,
        [
            "classifierId",
            "equipmentId",
            "topology",
            "occupancyColumn",
            "tolerances",
            "commands",
            "mode",
        ],
        [],
        "",
    )
    if binding["classifierId"] != CLASSIFIER:
        fail("/classifierId", "unknown classifier")
    if binding["topology"] != "single-duct-hydronic-ahu":
        fail("/topology", "unsupported topology", "unsupported_topology")
    column(binding["equipmentId"], "/equipmentId")
    column(binding["occupancyColumn"], "/occupancyColumn")
    expected = dict(
        heating=params["heatingTolerance"],
        cooling=params["coolingTolerance"],
        mixing=params["damperTolerance"],
    )
    tolerance(binding["tolerances"], expected, "/tolerances")
    commands = binding["commands"]
    command_keys = ["heatingColumn", "coolingColumn", "mixingColumn", "minimumMixingCommand"]
    object_keys(commands, [], command_keys, "/commands")
    for key, value in commands.items():
        if key == "minimumMixingCommand":
            endpoint(value, "/commands/" + key)
        else:
            column(value, "/commands/" + key)
    mode = binding["mode"]
    if not isinstance(mode, dict):
        fail("/mode", "expected object")
    if mode.get("kind") == "derived":
        object_keys(mode, ["kind", *command_keys], [], "/mode")
        for key in command_keys:
            if key == "minimumMixingCommand":
                endpoint(mode[key], "/mode/" + key)
            else:
                column(mode[key], "/mode/" + key)
        for key in commands:
            if commands[key] != mode[key]:
                fail("/commands/" + key, "classifier and predicate sources differ")
    elif mode.get("kind") == "supplied":
        object_keys(mode, ["kind", "column", "provenance"], [], "/mode")
        column(mode["column"], "/mode/column")
        proof = mode["provenance"]
        object_keys(proof, ["classifierId", "policyId", "tolerances"], [], "/mode/provenance")
        for key, value in (("classifierId", CLASSIFIER), ("policyId", POLICY)):
            if proof[key] != value:
                fail("/mode/provenance/" + key, "unknown provenance identity")
        tolerance(proof["tolerances"], expected, "/mode/provenance/tolerances")
    else:
        fail("/mode/kind", "unknown context source")
    for signal, key in (("h", "heatingColumn"), ("c", "coolingColumn"), ("d", "mixingColumn")):
        if signal in SIGNALS[number] and key not in commands:
            fail("/commands/" + key, "explicit predicate command binding required")
    if "d" in SIGNALS[number] and "minimumMixingCommand" not in commands:
        fail("/commands/minimumMixingCommand", "explicit minimum binding required")
    return number, params, deepcopy(binding)


def input_rows(frame, number, binding):
    if not isinstance(frame, pd.DataFrame) or frame.columns.has_duplicates:
        fail("/columns", "unique-column DataFrame required", "invalid_input")
    if any(not isinstance(name, str) for name in frame.columns):
        fail("/columns", "column names must be strings", "invalid_input")
    required = {binding["occupancyColumn"]}
    for signal in SIGNALS[number]:
        if signal not in ("h", "c", "d"):
            required.add(ROLES[signal])
    for owner in (binding["commands"], binding["mode"]):
        for name, source in owner.items():
            if name.endswith("Column") or name == "column":
                required.add(source)
            elif name == "minimumMixingCommand" and "column" in source:
                required.add(source["column"])
    for name in sorted(required - set(frame.columns)):
        escaped = name.replace("~", "~0").replace("/", "~1")
        fail("/columns/" + escaped, "bound column absent", "missing_column")
    if "equipment_id" in frame:
        labels = frame["equipment_id"].tolist()
        if any(not isinstance(label, str) or label != binding["equipmentId"] for label in labels):
            code = (
                "mixed_equipment"
                if len(set(map(str, labels))) > 1
                else "equipment_identity_mismatch"
            )
            fail("/columns/equipment_id", "all labels must equal declared hardware ID", code)
    times = []
    previous_ns = None
    clock_domain: str | None = None
    for index, value in enumerate(frame.index):
        original_ns = None
        current_domain = "datetime" if isinstance(value, pd.Timestamp) else "numeric"
        if isinstance(value, pd.Timestamp):
            offset = value.utcoffset()
            valid = value.tzinfo is not None and offset is not None and offset.total_seconds() == 0
            now = None
            if valid and not pd.isna(value):
                try:
                    original_ns = value.value
                    whole = abs(original_ns) // 1_000_000_000
                    if original_ns < 0:
                        whole = -whole
                    remainder = original_ns - whole * 1_000_000_000
                    now = scalar(float(whole) + float(remainder) / 1_000_000_000)
                except (OverflowError, ValueError):
                    now = None
            if original_ns is not None and previous_ns is not None:
                exact_link = original_ns - previous_ns == 60_000_000_000
                projected_link = now is not None and now - times[-1] == 60.0
                if original_ns <= previous_ns or exact_link != projected_link:
                    fail(
                        f"/rows/{index}/timestamp",
                        "datetime projection must preserve original order and exact60 links",
                        "invalid_timestamp",
                    )
        else:
            now = scalar(value)
        if now is None or (times and now <= times[-1]):
            fail(
                f"/rows/{index}/timestamp",
                "finite increasing UTC time required",
                "invalid_timestamp",
            )
        if clock_domain is not None and current_domain != clock_domain:
            fail(
                f"/rows/{index}/timestamp",
                "one homogeneous datetime or numeric clock domain required",
                "invalid_timestamp",
            )
        times.append(now)
        previous_ns = original_ns
        clock_domain = current_domain
    return times, frame.to_dict("records")
