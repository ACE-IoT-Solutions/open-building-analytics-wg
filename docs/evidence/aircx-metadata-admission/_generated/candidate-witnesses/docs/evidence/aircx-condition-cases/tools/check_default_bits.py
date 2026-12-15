"""Compare separate native-style static conversions to preauthored/reference bit witnesses."""

import json
from pathlib import Path
import struct

from aircx_clock import ContractError
from aircx_parameters import DEFINITIONS, canonical_default, effective_wire

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "controls/default-bit-reference"
index = json.loads((REF / "index.json").read_text())
count = 0
for part in index["parts"]:
    for row in json.loads((ROOT / part["path"]).read_text())["rows"]:
        source = float(row["sourceDefaultLiteral"])
        default = canonical_default(
            source, row["sourceUnit"], "/parameters/" + row["id"]
        )
        wire = effective_wire(default, row["sourceUnit"], "/parameters/" + row["id"])
        assert struct.pack(">d", default).hex() == row["canonicalDefaultBits"], row[
            "id"
        ]
        assert struct.pack(">d", wire).hex() == row["effectiveWireBits"], row["id"]
        count += 1
controls = json.loads((REF / "literal-controls.json").read_text())["controls"]
for control in controls:
    try:
        value = effective_wire(
            float(control["canonicalLiteral"]),
            control["sourceUnit"],
            "/parameters/probe",
        )
        actual = {"wireBits": struct.pack(">d", value).hex()}
    except ContractError as error:
        actual = {"error": error.code}
    assert actual == control["expected"], (control["id"], actual, control["expected"])
assert len(DEFINITIONS) == index["baseDefinitions"] == 55
print(
    json.dumps(
        {
            "defaultBitWitnessesPassed": count,
            "literalPrimitiveControlsPassed": len(controls),
            "defaultRoundTripDifferences": index["roundTripDifferences"],
            "scope": "static codec only; no condition expected arrays/evaluator",
        }
    )
)
