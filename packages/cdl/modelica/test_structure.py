"""Hand-authored structural controls; no numerical rule expectations."""

from copy import deepcopy
from typing import Any
import pytest
from packages.cdl.modelica.check_exports import structure, constraint_roundtrip


def snapshot() -> dict[str, Any]:
    return {
        "assignments": [{"name": "threshold", "value": {"type": "real", "value": 2.0}}],
        "class": {
            "parameters": [
                {
                    "name": "threshold",
                    "data_type": "Real",
                    "dimensions": [],
                    "units": {"unit": None},
                    "default": {"type": "real", "value": 1.0},
                    "min": {"type": "integer", "value": 0},
                    "max": {"type": "integer", "value": 10},
                }
            ],
            "inputs": [
                {
                    "name": "valid",
                    "data_type": "Boolean",
                    "dimensions": [],
                    "units": {"unit": "http://qudt.org/vocab/unit/UNITLESS"},
                }
            ],
            "outputs": [],
            "body": {
                "instances": [
                    {
                        "name": "constant",
                        "class": "standard:Constant",
                        "assignments": [{"name": "k", "value": {"type": "real", "value": 2.0}}],
                    }
                ],
                "connections": [
                    {
                        "a": {"instance": None, "connector": "valid"},
                        "b": {"instance": "constant", "connector": "u"},
                    }
                ],
            },
        },
    }


def test_values_bounds_and_connections_are_not_ignored():
    original = snapshot()
    for mutate in [
        lambda p: p["assignments"][0]["value"].update(value=3.0),
        lambda p: p["class"]["parameters"][0]["max"].update(value=11),
        lambda p: p["class"]["body"]["connections"][0]["b"].update(connector="wrong"),
        lambda p: p["class"]["body"]["instances"][0]["assignments"][0]["value"].update(value=3.0),
        lambda p: p["class"]["body"]["instances"][0].update({"class": "wrong:Constant"}),
    ]:
        changed = deepcopy(original)
        mutate(changed)
        assert structure(original) != structure(changed)


def test_only_documented_scalar_and_boolean_unit_normalization():
    original = snapshot()
    returned = deepcopy(original)
    returned["assignments"][0]["value"] = {"type": "integer", "value": 2}
    returned["class"]["inputs"][0]["units"]["unit"] = None
    assert structure(original) == structure(returned)
    returned["class"]["inputs"][0]["data_type"] = "Real"
    assert structure(original) != structure(returned)


def test_exact_binary64_value_is_compared():
    original = snapshot()
    returned = deepcopy(original)
    returned["assignments"][0]["value"]["value"] = float.fromhex("0x1.0000000000001p+1")
    assert structure(original) != structure(returned)


def test_large_integer_coercion_cannot_silently_erase_bits():
    original = snapshot()
    original["assignments"][0]["value"] = {"type": "integer", "value": 2**53 + 1}
    with pytest.raises(RuntimeError, match="Integer comparison"):
        structure(original)


def test_meaningful_profile_constraints_cannot_be_normalized_away():
    original = snapshot()
    original["class"]["meta"] = {"annotations": {"urn:oba:cdl:profileParameter:threshold": 2.0}}
    original["class"]["parameters"][0]["meta"] = {"annotations": {}}
    returned = deepcopy(original)
    assert not constraint_roundtrip(original, returned)["complete"]
    returned["class"]["parameters"][0]["meta"]["annotations"]["S231:isFinal"] = True
    assert constraint_roundtrip(original, returned)["complete"]
