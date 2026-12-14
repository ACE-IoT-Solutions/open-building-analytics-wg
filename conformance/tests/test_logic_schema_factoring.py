"""Independent shape controls for the factored recursive logic schema."""

import copy
import json
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.source_profiles import validate_profile  # noqa: E402
from scripts.validate_cards import validator  # noqa: E402

EVIDENCE = ROOT / "docs/evidence/logic-schema-factoring"
CONTROLS = json.loads((EVIDENCE / "preauthored-controls.json").read_text())
SCHEMA = json.loads((ROOT / "spec/logic.schema.json").read_text())
LOGIC_VALIDATOR = validator("logic.schema.json", root=ROOT)


@pytest.mark.parametrize("control", CONTROLS, ids=lambda control: control["id"])
def test_independent_shapes(control):
    assert LOGIC_VALIDATOR.is_valid(control["logic"]) is control["valid"]


def test_factoring_preserves_all_nonoperator_structure():
    old = json.loads((EVIDENCE / "old-logic.schema.json").read_text())
    new = copy.deepcopy(SCHEMA)
    # Project away the additive0.4 family guards; the complete0.3 core stays exact.
    for name in ("aparExpression", "aparOperation", "nonAparExpression", "nonAparOperation"):
        new["$defs"].pop(name)
    new["$defs"]["expression"]["oneOf"] = [
        branch
        for branch in new["$defs"]["expression"]["oneOf"]
        if "aparOperand" not in branch.get("properties", {})
    ]
    operation = new["$defs"].pop("operation")
    new["$defs"]["expression"]["oneOf"][-1] = old["$defs"]["expression"]["oneOf"][-1]
    assert new == old
    old_ops = old["$defs"]["expression"]["oneOf"][-1]["oneOf"]
    assert operation["properties"]["op"]["enum"] == [
        branch["properties"]["op"]["const"] for branch in old_ops
    ]
    assert operation["properties"]["args"]["items"] == {"$ref": "#/$defs/expression"}
    for branch in old_ops:
        op = branch["properties"]["op"]["const"]
        matching = [
            group for group in operation["allOf"] if op in group["if"]["properties"]["op"]["enum"]
        ]
        assert len(matching) == 1
        original = branch["properties"]["args"]
        assert matching[0]["then"]["properties"]["args"] == {
            key: value for key, value in original.items() if key in {"minItems", "maxItems"}
        }


def test_source_operand_still_requires_profile_boundary():
    canonical = json.loads((ROOT / "rules/g36.mzvav/fc01/card.yaml").read_text())
    canonical["logic"] = {"kind": "expression", "expression": {"sourceOperand": "MAT"}}
    # The recursive schema is shared. Semantic admission is still profile-specific.
    assert LOGIC_VALIDATOR.is_valid(canonical["logic"])
    assert "Source operands require an explicit source-profile pipeline" in validate_profile(
        canonical, ROOT
    )
    source = json.loads((ROOT / "rules/openfdd/fc1/card.yaml").read_text())
    assert not validate_profile(source, ROOT)
