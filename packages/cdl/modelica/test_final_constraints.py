"""Hand-defined metadata controls; no fault arithmetic or generated expectations."""

from copy import deepcopy
import inspect
from typing import Any
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from packages.cdl.modelica.final_constraints import recover, parameter_flags  # noqa: E402
from packages.cdl.modelica.check_exports import constraint_roundtrip  # noqa: E402


def ast() -> dict[str, Any]:
    elements = []
    for name, final in (("pressureError", False), ("smoothingSeconds", True)):
        elements.append(
            {
                "is_final": final,
                "redeclare": False,
                "inner": False,
                "outer": False,
                "replaceable": False,
                "component_clause": {
                    "type_prefix": "parameter",
                    "type_specifier": {
                        "name": {"name_parts": [{"dot_op": False, "identifier": "Real"}]}
                    },
                    "component_list": {
                        "component_declaration_list": [{"declaration": {"identifier": name}}]
                    },
                },
            }
        )
    return {
        "final_class_definitions": [
            {
                "is_final": False,
                "class_definition": {
                    "encapsulated": False,
                    "class_prefixes": "block",
                    "class_specifier": {
                        "long_class_specifier": {
                            "identifier": "Oba_FinalControl",
                            "composition": {"element_list": {"elements": elements}},
                        }
                    },
                },
            }
        ]
    }


def elements(raw):
    return raw["final_class_definitions"][0]["class_definition"]["class_specifier"][
        "long_class_specifier"
    ]["composition"]["element_list"]["elements"]


def cxf() -> dict[str, Any]:
    prefix = "ex:Oba_FinalControl"
    return {
        "@context": {"S231": "http://data.ashrae.org/S231#", "ex": "http://example.org#"},
        "@graph": [
            {
                "@id": prefix,
                "@type": "S231:Block",
                "S231:hasParameter": [
                    {"@id": prefix + ".pressureError"},
                    {"@id": prefix + ".smoothingSeconds"},
                ],
            },
            {
                "@id": prefix + ".pressureError",
                "@type": "S231:Parameter",
                "S231:label": "pressureError",
                "S231:value": 25,
            },
            {
                "@id": prefix + ".smoothingSeconds",
                "@type": "S231:Parameter",
                "S231:label": "smoothingSeconds",
                "S231:value": 300,
            },
        ],
    }


def snapshot(graph, original=False):
    return {
        "class": {
            "meta": {
                "annotations": {"urn:oba:cdl:profileParameter:smoothingSeconds": 300}
                if original
                else {}
            },
            "parameters": [
                {
                    "name": node["S231:label"],
                    "meta": {
                        "annotations": {"S231:isFinal": node["S231:isFinal"]}
                        if "S231:isFinal" in node
                        else {}
                    },
                }
                for node in graph["@graph"]
                if node["@type"] == "S231:Parameter"
            ],
        }
    }


def test_recovery_reads_ast_flags_without_expected_card_or_lock_list():
    original = cxf()
    recovered = recover(ast(), original)
    assert original == cxf()
    assert recovered["@graph"][1]["S231:isFinal"] is False
    assert recovered["@graph"][2]["S231:isFinal"] is True
    assert list(inspect.signature(recover).parameters) == ["raw", "bare_cxf"]
    stripped = deepcopy(recovered)
    for node in stripped["@graph"]:
        node.pop("S231:isFinal", None)
    assert stripped == original


@pytest.mark.parametrize(
    ("index", "final", "field"), [(0, True, "unexpectedFinal"), (1, False, "missingFinal")]
)
def test_add_remove_final_and_editable_pressure_are_meaningful(index, final, field):
    raw = ast()
    elements(raw)[index]["is_final"] = final
    actual = snapshot(recover(raw, cxf()))
    expected = snapshot(cxf(), original=True)
    result = constraint_roundtrip(expected, actual)
    assert result["complete"] is False
    assert result[field] == ["pressureError" if index == 0 else "smoothingSeconds"]


@pytest.mark.parametrize("bad", [None, 1, "true"])
def test_missing_or_nonboolean_final_is_not_inferred(bad):
    raw = ast()
    if bad is None:
        elements(raw)[0].pop("is_final")
    else:
        elements(raw)[0]["is_final"] = bad
    with pytest.raises(ValueError, match="explicit Boolean"):
        recover(raw, cxf())


def test_duplicate_declarations_and_multiple_roots_fail_closed():
    raw = ast()
    elements(raw).append(deepcopy(elements(raw)[0]))
    with pytest.raises(ValueError, match="Duplicate raw"):
        recover(raw, cxf())
    raw = ast()
    raw["final_class_definitions"].append(deepcopy(raw["final_class_definitions"][0]))
    with pytest.raises(ValueError, match="one raw"):
        recover(raw, cxf())


@pytest.mark.parametrize("mutation", ["missing", "extra", "duplicate", "root", "conflict"])
def test_cxf_scope_inventory_and_conflicts_are_not_silently_repaired(mutation):
    graph = cxf()
    root = graph["@graph"][0]
    if mutation == "missing":
        root["S231:hasParameter"].pop()
    elif mutation == "extra":
        root["S231:hasParameter"].append({"@id": "ex:Oba_FinalControl.extra"})
    elif mutation == "duplicate":
        root["S231:hasParameter"].append(deepcopy(root["S231:hasParameter"][0]))
    elif mutation == "root":
        root["@id"] = "ex:WrongName"
    else:
        graph["@graph"][1]["S231:isFinal"] = True
    with pytest.raises(ValueError):
        recover(ast(), graph)


def test_comment_and_string_fields_never_supply_qualifiers():
    raw = ast()
    elements(raw)[0]["comment"] = {"string_comment": "final parameter Real pressureError"}
    raw["comment"] = "final parameter Real decoy"
    assert parameter_flags(raw)[1] == {"pressureError": False, "smoothingSeconds": True}
