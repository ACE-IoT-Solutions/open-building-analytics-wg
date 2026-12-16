"""Expose pinned complete native literals and contracts without evaluating or inferring inputs."""

import json
from pathlib import Path

from conformance.unitary_fcu import native_cases


def presentation(root: Path, card: Path, public: dict):
    list(native_cases(root, json.loads(card.read_text())["id"]))
    examples = []
    for authority in sorted(card.parent.glob("native-vectors/*/authority.json")):
        metadata = json.loads(authority.read_text())
        base = f"{metadata['ruleId']}/native/{authority.parent.name}"
        for name in ("request.json", "expected.json", "authority.json"):
            public[f"{base}/{name}"] = (authority.parent / name).read_bytes()
        examples.append(
            {
                "id": metadata["authorityId"],
                "requestJson": (authority.parent / "request.json").read_text(),
                "url": f"./vectors/{base}/request.json",
                "expectedUrl": f"./vectors/{base}/expected.json",
                "authorityUrl": f"./vectors/{base}/authority.json",
            }
        )
    contract = root / "spec/unitary-native/fcu-v1"
    paths = list(contract.rglob("*.schema.json"))
    paths.append(contract / "amendments/v3/vocabulary.schema.json")
    paths.append(root / "spec/unitary-binding.schema.json")
    for path in paths:
        public["_fcu-contracts/" + path.relative_to(root).as_posix()] = path.read_bytes()
    for source, target in [
        ("docs/unitary-native/diagnostic-profile-v1.md", "diagnostic-profile-v1.md"),
        ("docs/unitary-native/fcu-science.md", "fcu-science.md"),
        ("spec/unitary-native/fcu-v1/amendments/v4/README.md", "v4-operational-resolution.md"),
    ]:
        public["_fcu-contracts/" + target] = (root / source).read_bytes()
    return examples
