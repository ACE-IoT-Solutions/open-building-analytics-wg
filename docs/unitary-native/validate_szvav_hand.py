"""Source-schema and literal-shape validation only; never evaluates detector logic."""

import json
import os
from pathlib import Path
from typing import Any, cast
from jsonschema import Draft202012Validator

SOURCE = Path(os.environ.get("OBA_SZVAV_SOURCE_ROOT", Path(__file__).resolve().parents[2]))
BASE = Path(__file__).resolve().parent


def expand_refs(value, path) -> Any:
    if isinstance(value, list):
        return [expand_refs(item, path) for item in value]
    if not isinstance(value, dict):
        return value
    if "$ref" in value:
        name, _, fragment = value["$ref"].partition("#")
        target = (path.parent / name).resolve() if name else path
        document = json.loads(target.read_text())
        for key in fragment.strip("/").split("/") if fragment else []:
            document = document[int(key)] if isinstance(document, list) else document[key]
        return expand_refs(document, target)
    return {key: expand_refs(item, path) for key, item in value.items() if key != "$id"}


def main():
    cases = sorted((BASE / "szvav-hand-cases").iterdir())
    errors = []
    for name, filename in [("request", "request"), ("response", "expected")]:
        schema_path = SOURCE / "spec/unitary-native/szvav-v1" / f"{name}.schema.json"
        # jsonschema stub exports its concrete generated class as a Protocol.
        validator = cast(Any, Draft202012Validator)(
            expand_refs(json.loads(schema_path.read_text()), schema_path)
        )
        for case in cases:
            for error in validator.iter_errors(json.loads((case / f"{filename}.json").read_text())):
                errors.append({"case": case.name, "kind": filename, "message": error.message})
    for case in cases:
        data = json.loads((case / "expected.json").read_text())
        trace = data["trace"]
        authority = json.loads((case / "authority.json").read_text())
        assert authority["assertedRaw"] == data["result"]["raw"], (case, "assertedRaw")
        assert authority["assertedConfirmed"] == data["result"]["confirmed"], (
            case,
            "assertedConfirmed",
        )
        request = json.loads((case / "request.json").read_text())
        assert trace["timestampUtc"] == request["timestampsUtc"], case
        count = len(trace["timestampUtc"])
        for key in ("state", "transitionCount", "rawReason", "operatorSuppression", "heldSeconds"):
            assert len(trace[key]) == count, (case, key)
        for key in ("activeSeconds", "coveredSeconds", "faultSeconds"):
            assert (
                sum(segment[key] for segment in trace["segments"]) == data["result"]["summary"][key]
            )
    receipt = {
        "cases": len(cases),
        "schemaErrors": errors,
        "shapeAndDurationReconciliation": "pass",
        "currentAuthorityAssertionConsistency": "pass",
        "scope": "schema and literal invariants only; no predicate/source admission or conformance",
    }
    (BASE / "szvav-hand-validation.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt))
    assert not errors


if __name__ == "__main__":
    main()
