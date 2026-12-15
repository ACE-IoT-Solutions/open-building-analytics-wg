from pathlib import Path
import sys
import json

R = Path("/private/tmp/oba-aircx-reviewed-hand-corpus-20261214")
B = R / "docs/evidence/aircx-additional-scalar-overlay"
sys.path.insert(0, str(R / "docs/evidence/aircx-condition-cases/tools"))
from author_default_bit_reference import inverse, wire, bits  # noqa: E402
from aircx_parameters import canonical_default, effective_wire  # noqa: E402

plan = json.loads((B / "hand-plan.json").read_text())
rows = []
for n in plan["nominalWireInputs"]:
    source = float(n)
    steps = []
    canonical = inverse(source, "°F", steps)
    effective = wire(canonical, "°F", steps)
    assert bits(canonical) == bits(canonical_default(source, "°F", "/scalar"))
    assert bits(effective) == bits(effective_wire(canonical, "°F", "/scalar"))
    rows.append(
        {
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
    )
p = B / "witnesses.json"
p.write_text(json.dumps({"wireUnit": "°F", "witnesses": rows}, indent=2) + "\n")
# Only scalar evidence, never any full-condition expected output.
print([(x["id"], x["roundTripBitsChanged"]) for x in rows])
