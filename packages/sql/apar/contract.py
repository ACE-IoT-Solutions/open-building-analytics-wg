"""Resolve trusted APAR parameters and explicit context sources as static data."""

from .values import fail, numeric, object_keys, pointer, text

CLASSIFIER = "oba-apar-context-v1"
POLICY = "oba-apar-table-v1"
COMMANDS = ("heatingColumn", "coolingColumn", "mixingColumn", "minimumMixingCommand")


def endpoint(value, path, *, lexical=False):
    object_keys(value, (), ("constant", "column"), path)
    if len(value) != 1:
        fail(path, "Declare exactly one constant or column endpoint")
    if "column" in value:
        text(value["column"], pointer(path, "column"))
    else:
        number = numeric(value["constant"], lexical=lexical)
        if number is None or not 0 <= number < 100:
            fail(path, "Constant minimum must be finite and in [0,100)")


def command_sources(value, path, *, derived=False, lexical=False):
    object_keys(
        value,
        COMMANDS if derived else (),
        (*COMMANDS, "kind") if derived else COMMANDS,
        path,
    )
    for key in COMMANDS:
        if key in value:
            if key == "minimumMixingCommand":
                endpoint(value[key], pointer(path, key), lexical=lexical)
            else:
                text(value[key], pointer(path, key))


def tolerance_record(value, expected, path, *, lexical=False):
    object_keys(value, ("heating", "cooling", "mixing"), (), path)
    for key, expected_value in expected.items():
        number = numeric(value[key], lexical=lexical)
        if number is None or not 0 <= number < 0.5 or number != expected_value:
            fail(
                pointer(path, key),
                "Require exact finite resolved classification tolerance",
            )


def same_endpoint(left, right, *, lexical=False):
    if left.keys() != right.keys():
        return False
    if "column" in left:
        return left["column"] == right["column"]
    return numeric(left["constant"], lexical=lexical) == numeric(right["constant"], lexical=lexical)


def resolve(card, registry_rule, overrides, binding, *, lexical=False):
    """Only metadata validation; never classify a row or calculate an operand."""
    definitions = {record["name"]: record for record in card["parameters"]}
    if overrides is None:
        overrides = {}
    object_keys(overrides, (), definitions, "/parameters")
    params = {}
    for key, definition in definitions.items():
        value = numeric(overrides.get(key, definition["default"]), lexical=lexical)
        if value is None or not definition["min"] <= value <= definition["max"]:
            fail(
                pointer("/parameters", key),
                "Finite numeric value outside parameter domain",
            )
        params[key] = value
    object_keys(
        binding,
        (
            "classifierId",
            "equipmentId",
            "topology",
            "occupancyColumn",
            "tolerances",
            "commands",
            "mode",
        ),
        (),
        "",
    )
    if type(binding["classifierId"]) is not str or binding["classifierId"] != CLASSIFIER:
        fail("/classifierId", "Unknown classifier")
    if type(binding["topology"]) is not str or binding["topology"] != "single-duct-hydronic-ahu":
        fail("/topology", "Unsupported topology", "unsupported_topology")
    text(binding["equipmentId"], "/equipmentId")
    text(binding["occupancyColumn"], "/occupancyColumn")
    expected = dict(
        heating=params["heatingTolerance"],
        cooling=params["coolingTolerance"],
        mixing=params["damperTolerance"],
    )
    tolerance_record(binding["tolerances"], expected, "/tolerances", lexical=lexical)
    command_sources(binding["commands"], "/commands", lexical=lexical)
    mode = binding["mode"]
    if type(mode) is not dict:
        fail("/mode", "Expected an object")
    if type(mode.get("kind")) is str and mode["kind"] == "derived":
        command_sources(mode, "/mode", derived=True, lexical=lexical)
        for key, value in binding["commands"].items():
            agrees = (
                same_endpoint(value, mode[key], lexical=lexical)
                if key == "minimumMixingCommand"
                else value == mode[key]
            )
            if not agrees:
                fail(pointer("/commands", key), "Classifier and predicate sources differ")
    elif type(mode.get("kind")) is str and mode["kind"] == "supplied":
        object_keys(mode, ("kind", "column", "provenance"), (), "/mode")
        text(mode["column"], "/mode/column")
        proof = mode["provenance"]
        object_keys(proof, ("classifierId", "policyId", "tolerances"), (), "/mode/provenance")
        for key, identity in (("classifierId", CLASSIFIER), ("policyId", POLICY)):
            if type(proof[key]) is not str or proof[key] != identity:
                fail(pointer("/mode/provenance", key), "Unknown provenance identity")
        tolerance_record(
            proof["tolerances"],
            expected,
            "/mode/provenance/tolerances",
            lexical=lexical,
        )
    else:
        fail("/mode/kind", "Unknown context source")
    operands = registry_rule["operands"]
    for symbol, key in (
        ("h", "heatingColumn"),
        ("c", "coolingColumn"),
        ("d", "mixingColumn"),
    ):
        if symbol in operands and key not in binding["commands"]:
            fail(pointer("/commands", key), "Explicit predicate command binding required")
    if "d" in operands and "minimumMixingCommand" not in binding["commands"]:
        fail("/commands/minimumMixingCommand", "Explicit minimum binding required")
    return params
