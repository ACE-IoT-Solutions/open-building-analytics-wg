"""Independent scalar/literal arithmetic only, not an adapter or source evaluator."""

from pathlib import Path
from fractions import Fraction
import json
import struct

OUT = Path(__file__).parent / "_generated"


def bits(value):
    return struct.pack(">d", value).hex()


rows = []
for token, expected_bits in [
    ("-0", "8000000000000000"),
    ("-1e-400", "8000000000000000"),
    ("1e-400", "0000000000000000"),
    ("5e-324", "0000000000000001"),
]:
    # Python stdlib scalar conversion checks the independently declared signed/half-minsub magnitudes.
    assert bits(float(token)) == expected_bits
    rows.append(
        {
            "rawNumber": token,
            "expectedBinary64": expected_bits,
            "scope": "scalar interpretation only; no aggregate/source SQL text-input claim",
        }
    )
parameters = []
for token, result_bits, literal in [
    ("-0.0", "8000000000000000", "0"),
    ("0.5", "403e000000000000", "30"),
    ("15", "408c200000000000", "900"),
    ("5e-324", "000000000000003c", "2.96e-322"),
]:
    value = float(token)
    rounded = value * 60
    if value != 0:
        assert rounded == float(Fraction.from_float(value) * 60)
    assert bits(rounded) == result_bits
    # Exact source renderer's stated integer/repr branch, checked here without importing it.
    independent_text = str(int(rounded)) if rounded.is_integer() else repr(rounded)
    assert independent_text == literal
    parameters.append(
        {
            "confirmMinLexeme": token,
            "multiply60Bits": result_bits,
            "expectedRenderedLiteral": literal,
            "basis": "binary64 product of original scalar then renderer integer/repr branch",
            "scope": "parameter primitive only; no new SQL/aggregate outcome",
        }
    )
(OUT / "scalar-literal-controls.json").write_text(
    json.dumps({"cells": rows, "sourceConfirmation": parameters}, indent=2) + "\n"
)
print(
    json.dumps(
        {
            "signedAndUnderflowScalar": len(rows),
            "sourceConfirmationLiteral": len(parameters),
            "detectorCalls": 0,
            "sourceQueries": 0,
        }
    )
)
