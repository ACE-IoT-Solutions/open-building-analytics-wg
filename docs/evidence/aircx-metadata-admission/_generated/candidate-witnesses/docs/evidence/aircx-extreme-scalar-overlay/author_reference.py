from pathlib import Path
import json
import sys

R = Path("/tmp/oba-aircx-final-hand-corpus-20261214")
B = R / "docs/evidence/aircx-extreme-scalar-overlay"
sys.path.insert(0, str(R / "docs/evidence/aircx-condition-cases/tools"))
from author_default_bit_reference import inverse, wire, bits  # noqa: E402
from aircx_parameters import canonical_default, effective_wire  # noqa: E402

plan = json.loads((B / "hand-plan.json").read_text())
rows = []
for n in plan["nominalWireInputs"]:
    source = float(n)
    steps = []
    try:
        canonical = inverse(source, "°F", steps)
        effective = wire(canonical, "°F", steps)
        assert bits(canonical) == bits(canonical_default(source, "°F", "/scalar"))
        assert bits(effective) == bits(effective_wire(canonical, "°F", "/scalar"))
        row = {
            "id": f"°F:{n}",
            "nominalWire": n,
            "canonicalValue": canonical,
            "canonicalBits": bits(canonical),
            "effectiveWire": effective,
            "effectiveWireBits": bits(effective),
            "effectiveWireHex": effective.hex(),
            "roundTripBitsChanged": bits(source) != bits(effective),
            "steps": steps,
        }
    except ArithmeticError:
        row = {
            "id": f"°F:{n}",
            "primitiveRefusal": "unrepresentable_static_value",
            "steps": steps,
        }
    rows.append(row)
for i, row in enumerate(rows):
    p = B / f"witness-{i + 1}.json"
    p.write_text(json.dumps(row, indent=2) + "\n")
print(
    [(x["id"], x.get("roundTripBitsChanged"), x.get("primitiveRefusal")) for x in rows]
)
