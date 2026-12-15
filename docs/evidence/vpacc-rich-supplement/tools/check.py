"""Custody, schema, alignment and signed-zero checks; no rule evaluator."""

import hashlib
import json
import math
from pathlib import Path
from typing import Any, cast

from jsonschema import Draft202012Validator
from referencing import Registry, Resource

ROOT = Path(__file__).resolve().parents[4]
PACKAGE = Path(__file__).resolve().parents[1]

schema = json.loads((ROOT / "spec/vpacc-native-result.schema.json").read_text())
legacy = json.loads((ROOT / "spec/vpacc-vector-expected.schema.json").read_text())
registry = Registry().with_resource(
    "vpacc-vector-expected.schema.json", Resource.from_contents(legacy)
)
# jsonschema stubs expose this runtime concrete class through a protocol.
validator = cast(Any, Draft202012Validator)(schema, registry=registry)
paths = sorted((PACKAGE / "_generated/expected").glob("*.json"))
assert len(paths) == 12
for path in paths:
    result = json.loads(path.read_text())
    validator.validate(result)
    count = len(result["raw"])
    assert len(result["confirmed"]) == count
    for key, value in result["diagnostics"].items():
        if isinstance(value, list):
            assert len(value) == count, (path, key)
result = json.loads(
    (PACKAGE / "_generated/expected/fractional-origin-signed-zero-insufficient.json").read_text()
)
for key in ["error", "normalizedScore"]:
    assert math.copysign(1, result["diagnostics"][key][60]) == -1
    assert math.copysign(1, result["diagnostics"][key][61]) == 1
    assert math.copysign(1, result["diagnostics"][key][62]) == -1
for key in ["upperCusum", "lowerCusum"]:
    assert all(math.copysign(1, cell) == 1 for cell in result["diagnostics"][key])
manifest = json.loads((ROOT / "docs/evidence/vpacc-rich-hand-contracts/manifest.json").read_text())
for entry in manifest["files"]:
    assert hashlib.sha256((ROOT / entry["path"]).read_bytes()).hexdigest() == entry["sha256"]
print("12 supplemental schemas/alignment/signedzero pass; original160 rich73 pins unchanged")
