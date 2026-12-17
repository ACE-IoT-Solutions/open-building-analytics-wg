"""Check hand packet structure and independent scalar arithmetic, not a detector."""

import hashlib
import json
import struct
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).parent
packet_path = ROOT / "_generated" / "HAND-CONTROLS.json"
packet = json.loads(packet_path.read_bytes())
controls = {case["id"]: case for case in packet["controls"]}
assert len(controls) == len(packet["controls"]) == 15
assert packet["frameRecipe"]["parameters"]["confirm_min"] == 15
assert packet["frameRecipe"]["pollSeconds"] == 300
for case in controls.values():
    assert case["basis"] and case["comparisonScope"].startswith("declared property only")
    for key, value in case["delta"].items():
        if key != "parameters":
            assert isinstance(value, list) and len(value) == 6
assert 0.5 >= 0.5 and not 0.5 > 0.5
assert 0.05 < 0.06 < 0.0630902
assert 0.05 < 0.1 < 0.5
assert 15 - 5 > 4.444444 and 15 - 5 > 3.888889 + 2.777778
water, wet, approach, excess = 11.666667, 5.0, 3.888889, 2.777778
assert water > (wet + approach) + excess
assert not water - wet > approach + excess
hexes = [struct.pack(">d", value).hex() for value in (water, wet, approach, excess)]
assert hexes == controls["fan-association"]["expectedProperty"]["binary64InputsHex"]
held = [300, 300, 300, 300, 300, 0]
for rule in ("cw-apr-1", "cw-fan-1"):
    expected = controls[rule + "-startup"]["expectedProperty"]
    assert expected["pandasGatedRawMask"] == [False, True, True, True, True, True]
    for prefix, seconds in (("sql", 900), ("pandas", 600)):
        mask = expected[prefix + "ConfirmedMask"]
        assert (
            sum(duration for duration, confirmed in zip(held, mask, strict=True) if confirmed)
            == seconds
        )
        assert expected[prefix + "FaultSeconds"] == seconds
assert Fraction(600, 3600) == Fraction(1, 6)
assert Fraction(900, 3600) == Fraction(1, 4)
print(
    json.dumps(
        {
            "scope": "hand/scalar/recipe checks only",
            "controls": len(controls),
            "sha256": hashlib.sha256(packet_path.read_bytes()).hexdigest(),
            "evaluatorsCalled": 0,
            "binary64AssociationInputsHex": hexes,
        }
    )
)
