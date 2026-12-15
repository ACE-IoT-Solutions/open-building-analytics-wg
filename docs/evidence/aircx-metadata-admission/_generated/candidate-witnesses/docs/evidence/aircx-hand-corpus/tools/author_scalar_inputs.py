"""Primitive-only scalar evidence; never evaluates an FDD expression or outcome."""

import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / "aircx-condition-cases/tools"))
from author_default_bit_reference import bits, inverse, wire  # noqa: E402
from aircx_parameters import canonical_default, effective_wire  # noqa: E402

plan_path = HERE / "scalar-input-hand-plan.json"
plan = json.loads(plan_path.read_text())
paths = []
for group in plan["desiredSourceInputs"]:
    rows = []
    for nominal in group["values"]:
        source = float(nominal)
        steps = []
        canonical = inverse(source, group["unit"], steps)
        effective = wire(canonical, group["unit"], steps)
        actual = canonical_default(source, group["unit"], "/scalar")
        assert bits(actual) == bits(canonical)
        assert bits(effective_wire(actual, group["unit"], "/scalar")) == bits(effective)
        rows.append(
            {
                "id": f"{group['unit']}:{nominal}",
                "nominalWire": nominal,
                "canonicalValue": canonical,
                "canonicalBits": bits(canonical),
                "effectiveWire": effective,
                "effectiveWireBits": bits(effective),
                "effectiveWireHex": effective.hex(),
                "roundTripBitsChanged": bits(source) != bits(effective),
                "steps": steps,
            }
        )
    name = {"°F": "temperature", "inH2O": "duct-pressure", "psi": "loop-pressure"}[
        group["unit"]
    ]
    for start in range(0, len(rows), 8):
        path = HERE / f"scalar-{name}-{start // 8 + 1}.json"
        path.write_text(
            json.dumps(
                {"wireUnit": group["unit"], "witnesses": rows[start : start + 8]},
                indent=2,
            )
            + "\n"
        )
        paths.append(
            {"path": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
        )
(HERE / "scalar-reference-index.json").write_text(
    json.dumps(
        {
            "scope": "Scalar conversion only; no condition expected outcome generation",
            "planSha256": hashlib.sha256(plan_path.read_bytes()).hexdigest(),
            "parts": paths,
        },
        indent=2,
    )
    + "\n"
)
