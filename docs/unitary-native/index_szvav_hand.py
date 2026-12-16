"""Pin draft hand corpus and source witnesses; this does not freeze or admit it."""

import hashlib
import json
import os
from pathlib import Path

BASE = Path(__file__).resolve().parent
SOURCE = Path(os.environ.get("OBA_SZVAV_SOURCE_ROOT", Path(__file__).resolve().parents[2]))
PIN_PATHS = [
    "spec/unitary/registry.json",
    "spec/unitary-binding.schema.json",
    "spec/unitary-native/szvav-v1/request.schema.json",
    "spec/unitary-native/szvav-v1/response.schema.json",
    "spec/unitary-native/szvav-v1/amendments/v3/reason-policy.json",
    "spec/unitary-native/fcu-v1/amendments/v3/README.md",
    "spec/unitary-native/fcu-v1/amendments/v4/README.md",
    "docs/unitary-native/transport.md",
    "docs/unitary-native/trace.md",
    "docs/unitary-native/fcu-science.md",
    "docs/unitary-native/szvav-transport.md",
    "spec/vectors.md",
]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    pins = {
        "status": "draft-independent-review-open",
        "baseline": "cd360b6b",
        "sources": [{"path": name, "sha256": digest(SOURCE / name)} for name in PIN_PATHS],
        "scope": "source-hand authority only; no candidate or conformance outcome",
    }
    (BASE / "szvav-hand-source-pins.json").write_text(json.dumps(pins, indent=2) + "\n")
    cases = []
    for path in sorted((BASE / "szvav-hand-cases").iterdir()):
        authority_path = path / "authority.json"
        authority = json.loads(authority_path.read_text())
        # Format projection of existing explicit hand assertions, never evaluation.
        expected = json.loads((path / "expected.json").read_text())
        authority["assertedRaw"] = expected["result"]["raw"]
        authority["assertedConfirmed"] = expected["result"]["confirmed"]
        authority.update(
            sourceBaseline="cd360b6b",
            sourcePins="../../szvav-hand-source-pins.json",
            ruleLocator=json.loads((path / "expected.json").read_text())["ruleId"],
            suppliedStateFuture="OPEN; derived-only native-v1",
        )
        authority_path.write_text(json.dumps(authority, indent=2) + "\n")
        cases.append(
            {
                "id": path.name,
                "files": {
                    name: digest(path / f"{name}.json")
                    for name in ("request", "expected", "authority")
                },
            }
        )
    manifest = {
        "status": "draft-independent-review-open",
        "cases": cases,
        "caseCount": len(cases),
        "sourcePinsSha256": digest(BASE / "szvav-hand-source-pins.json"),
        "globalAdmission": False,
        "legacyWitnessChanges": False,
        "limitations": "Schema/invariants are not source-semantic or conformance approval.",
    }
    (BASE / "szvav-hand-draft-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    main()
