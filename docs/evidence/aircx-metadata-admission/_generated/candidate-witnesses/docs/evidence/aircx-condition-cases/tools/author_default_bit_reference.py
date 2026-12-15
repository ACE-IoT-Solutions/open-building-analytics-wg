"""Independent exact-rational primitive reference, not a condition evaluator.

Run only after the literal plan has been frozen. It serializes constant codec
witnesses from reviewed source-default metadata, never expected detector outcomes.
The separate semantic conversion helper must not import this reference.
"""

from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parents[1]
PROPOSAL = ROOT.parent / "aircx-condition-proposal"
PLAN = ROOT / "controls/default-wire-hand-plan.json"
R = float(Fraction(9, 5))
INCH = float("249.08891")
PSI = float("6894.757293168")


def bits(value):
    return struct.pack(">d", value).hex()


def rounded(exact):
    try:
        return float(exact)
    except OverflowError as error:
        raise ArithmeticError("unrepresentable_static_value") from error


def primitive(operation, left, right, steps):
    a, b = Fraction.from_float(left), Fraction.from_float(right)
    if operation == "add":
        exact = a + b
    elif operation == "subtract":
        exact = a - b
    elif operation == "multiply":
        exact = a * b
    elif operation == "divide":
        exact = a / b
    else:
        raise ValueError("unknown reference primitive")
    result = rounded(exact)
    if exact == 0 and operation in ("multiply", "divide"):
        result = math.copysign(
            0.0, math.copysign(1.0, left) * math.copysign(1.0, right)
        )
    steps.append(
        {
            "operation": operation,
            "leftBits": bits(left),
            "rightBits": bits(right),
            "exactNumerator": str(exact.numerator),
            "exactDenominator": str(exact.denominator),
            "resultBits": bits(result),
        }
    )
    return result


def inverse(source, unit, steps):
    if unit == "°F":
        return primitive("divide", primitive("subtract", source, 32.0, steps), R, steps)
    if unit == "°F difference":
        return primitive("divide", source, R, steps)
    if unit in ("inH2O", "psi"):
        return primitive("multiply", source, INCH if unit == "inH2O" else PSI, steps)
    if unit in ("%", "percentage-points", "count", "s"):
        return source
    raise ValueError("unreviewed default unit")


def wire(canonical, unit, steps):
    if unit == "°F":
        return primitive("add", primitive("multiply", canonical, R, steps), 32.0, steps)
    if unit == "°F difference":
        return primitive("multiply", canonical, R, steps)
    if unit in ("inH2O", "psi"):
        return primitive("divide", canonical, INCH if unit == "inH2O" else PSI, steps)
    if unit in ("%", "percentage-points", "count", "s"):
        return canonical
    raise ValueError("unreviewed wire unit")


def main():
    plan = json.loads(PLAN.read_text())
    assert (
        bits(R)
        == plan["referenceConstants"]["temperatureMultiplier"]["expectedBinary64Bits"]
    )
    params = json.loads((PROPOSAL / "parameter-contract.json").read_text())
    definitions = {}
    for part in params["definitionParts"]:
        definitions.update(json.loads((PROPOSAL / part).read_text()))
    rows = []
    for name, definition in sorted(definitions.items()):
        source = float(definition["sourceDefault"])
        steps = []
        canonical = inverse(source, definition["sourceUnit"], steps)
        effective = wire(canonical, definition["sourceUnit"], steps)
        rows.append(
            {
                "id": name,
                "sourceDefaultLiteral": repr(source),
                "sourceUnit": definition["sourceUnit"],
                "canonicalUnit": definition["canonicalUnit"],
                "nominalSourceBits": bits(source),
                "canonicalDefaultBits": bits(canonical),
                "effectiveWireBits": bits(effective),
                "canonicalDefaultLiteral": repr(canonical),
                "effectiveWireLiteral": repr(effective),
                "roundTripBitsChanged": bits(source) != bits(effective),
                "referenceSteps": steps,
            }
        )
    variants = set()
    for path in (PROPOSAL / "conditions").glob("*.json"):
        condition = json.loads(path.read_text())
        for name, value in condition.get("defaultOverridesByGroup", {}).items():
            if (
                name in condition["parameterNames"]
                and value != definitions[name]["sourceDefault"]
            ):
                variants.add((name, condition["groupId"], value))
    for name, group, value in sorted(variants):
        source = float(value)
        definition = definitions[name]
        steps = []
        canonical = inverse(source, definition["sourceUnit"], steps)
        effective = wire(canonical, definition["sourceUnit"], steps)
        rows.append(
            {
                "id": name + "@" + group,
                "sourceDefaultLiteral": repr(source),
                "sourceUnit": definition["sourceUnit"],
                "canonicalUnit": definition["canonicalUnit"],
                "nominalSourceBits": bits(source),
                "canonicalDefaultBits": bits(canonical),
                "effectiveWireBits": bits(effective),
                "canonicalDefaultLiteral": repr(canonical),
                "effectiveWireLiteral": repr(effective),
                "roundTripBitsChanged": bits(source) != bits(effective),
                "referenceSteps": steps,
            }
        )
    hand = []
    for control in plan["literalPrimitiveControls"]:
        steps = []
        try:
            result = wire(
                float(control["canonicalLiteral"]), control["sourceUnit"], steps
            )
            expected = {"wireBits": bits(result)}
            assert expected["wireBits"] == control["expectedWireBits"], control["id"]
        except ArithmeticError:
            expected = {"error": "unrepresentable_static_value"}
            assert control["expectedError"] == expected["error"], control["id"]
        hand.append(
            {
                "id": control["id"],
                "canonicalLiteral": control["canonicalLiteral"],
                "sourceUnit": control["sourceUnit"],
                "expected": expected,
                "referenceSteps": steps,
            }
        )
    # Independent scalar basis only: do not expand a time series or produce a condition verdict.
    steps = []
    mean = primitive("divide", 12.0, 20.0, steps)
    percent = primitive("multiply", mean, 100.0, steps)
    basis = next(
        v
        for v in plan["wholeBoundaryBasisNotOracles"]
        if v["id"] == "twenty-row-sixty-percent"
    )
    assert (
        bits(mean) == basis["expectedMeanBits"]
        and bits(percent) == basis["expectedPercentBits"]
    )
    output = ROOT / "controls/default-bit-reference"
    output.mkdir(exist_ok=True)
    parts = []
    for index in range(0, len(rows), 8):
        path = output / f"part-{index // 8 + 1:02}.json"
        payload = {
            "basis": "generated independent exact-rational primitive reference, not a hand condition oracle",
            "rows": rows[index : index + 8],
        }
        path.write_text(
            json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n"
        )
        parts.append(
            {
                "path": str(path.relative_to(ROOT)),
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            }
        )
    (output / "literal-controls.json").write_text(
        json.dumps(
            {"controls": hand, "scalarBasisSteps": steps},
            ensure_ascii=False,
            separators=(",", ":"),
        )
        + "\n"
    )
    manifest = {
        "scope": "Constant-codec primitive witnesses only; no condition oracles/evaluation",
        "planSha256": hashlib.sha256(PLAN.read_bytes()).hexdigest(),
        "defaultWitnesses": len(rows),
        "baseDefinitions": len(definitions),
        "groupVariants": len(variants),
        "parts": parts,
        "roundTripDifferences": [v["id"] for v in rows if v["roundTripBitsChanged"]],
    }
    (output / "index.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps(manifest))


if __name__ == "__main__":
    main()
