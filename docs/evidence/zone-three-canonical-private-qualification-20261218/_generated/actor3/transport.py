"""UNEXECUTED18 literal worksheet operations, not scientific candidate evaluations."""

import struct
from capture import observe, document

# Literal inputs/output bits transcribed from independent CONVERSION-WORKSHEET.md.
CASES = [
    ("C01", "identity", "0000000000000000", "0000000000000000"),
    ("C02", "identity", "8000000000000000", "8000000000000000"),
    ("C03", "divide100", "4049000000000000", "3fe0000000000000"),
    ("C04", "divide1000000", "411e848000000000", "3fe0000000000000"),
    ("C05", "divide100", "8000000000000000", "8000000000000000"),
    ("C06", "divide1000000", "0000000000000001", "0000000000000000"),
    ("C07", "divide100", "8000000000000001", "8000000000000000"),
    ("C08", "multiply100", "0000000000000001", "0000000000000064"),
    ("C09", "multiply1000000", "0000000000000001", "00000000000f4240"),
    ("C10", "multiply100", "7fefffffffffffff", "7ff0000000000000"),
    ("C11", "multiply1000000", "ffefffffffffffff", "fff0000000000000"),
    ("C12", "roundtrip100", "0000000000000001", "0000000000000000"),
    ("C13", "multiply100", "3fd3333333333333", "403e000000000000"),
    ("C14", "multiply100", "3fe3333333333333", "404e000000000000"),
    ("C15", "multiply1000000", "3f50624dd2f1a9fc", "408f400000000000"),
    ("C16", "strictLowerSelf", "3fd3333333333333", False),
    ("C17", "temperatureBands", "4036000000000000", [24.0, 20.0]),
    ("C18", "identity", "4072c00000000000", "4072c00000000000"),
]


def run(out):
    for identity, operation, bits, expected in CASES:
        primitive = dict(operation=operation, inputBits=bits, expected=expected)

        def call():
            value = struct.unpack(">d", bytes.fromhex(bits))[0]
            if operation == "divide100":
                return value / 100.0
            if operation == "divide1000000":
                return value / 1000000.0
            if operation == "multiply100":
                return value * 100.0
            if operation == "multiply1000000":
                return value * 1000000.0
            if operation == "roundtrip100":
                return (value / 100.0) * 100.0
            if operation == "strictLowerSelf":
                return value < value
            if operation == "temperatureBands":
                return [value + 2.0, value - 2.0]
            return value

        actual = observe(out, "transport-" + identity, primitive, call)
        if type(expected) is str:
            assert struct.pack(">d", actual).hex() == expected, identity
        else:
            assert type(actual) is type(expected) and actual == expected, identity
    document(
        out / "transport18.json",
        {
            "result": "PASS",
            "cases": 18,
            "scope": "literal worksheet scalar operations only; not candidate binding/converter coverage",
        },
    )
