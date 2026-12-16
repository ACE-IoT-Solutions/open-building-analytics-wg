"""Publish CURRENT literal SZVAV assets; no evaluation or answer projection."""

import hashlib
import json
from pathlib import Path
from typing import TypedDict
from urllib.parse import unquote, urlsplit

from conformance.unitary_szvav import IDS, native_cases

PROFILE = "oba-unitary-szvav-json-v1"
AUTHORITY = "oba-szvav-native-hand-20261216-v2"


class Example(TypedDict):
    id: str
    requestJson: str
    url: str
    expectedUrl: str
    authorityUrl: str
    sha256: dict[str, str]


class Contract(TypedDict):
    path: str
    url: str
    sha256: str


class Presentation(TypedDict):
    legacyConditionCount: int
    profileId: str
    authorityId: str
    stateScope: str
    examples: list[Example]
    contracts: list[Contract]


def schema_closure(root: Path):
    """Retain relative local schema references; refuse remote or escaping imports."""
    pending = list((root / "spec/unitary-native/szvav-v1").rglob("*.schema.json"))
    found = set()
    while pending:
        path = pending.pop().resolve()
        if path in found:
            continue
        path.relative_to(root.resolve())
        found.add(path)

        def visit(value):
            if isinstance(value, dict):
                reference = value.get("$ref")
                if reference:
                    parts = urlsplit(reference)
                    if parts.scheme or parts.netloc or parts.query:
                        raise ValueError("Published schema must use local references")
                    if parts.path:
                        pending.append(path.parent / unquote(parts.path))
                for child in value.values():
                    visit(child)
            elif isinstance(value, list):
                for child in value:
                    visit(child)

        visit(json.loads(path.read_bytes()))
    return sorted(found)


def presentation(root: Path, card: Path, public: dict[str, bytes]) -> Presentation:
    root, card = root.resolve(), card.resolve()
    rule_id = json.loads(card.read_bytes())["id"]
    if rule_id not in IDS:
        raise ValueError("Unknown canonical SZVAV identity")
    cases = list(native_cases(root, rule_id))  # Validates CURRENT and every frozen asset.
    examples: list[Example] = []
    for case in cases:
        case_id = case["id"].removeprefix("native:")
        folder = card.parent / "native-vectors" / case_id
        base = f"{rule_id}/native/{case_id}"
        pins = {}
        for name in ("request", "expected", "authority"):
            body = (folder / (name + ".json")).read_bytes()
            public[f"{base}/{name}.json"] = body
            pins[name] = hashlib.sha256(body).hexdigest()
        examples.append(
            dict(
                id=case["id"],
                requestJson=public[f"{base}/request.json"].decode("utf-8"),
                url=f"./vectors/{base}/request.json",
                expectedUrl=f"./vectors/{base}/expected.json",
                authorityUrl=f"./vectors/{base}/authority.json",
                sha256=pins,
            )
        )
    sources = schema_closure(root)
    sources += sorted((root / "spec/unitary-native/szvav-v1").rglob("*.json"))
    sources += sorted((root / "spec/unitary-native/szvav-v1").rglob("README.md"))
    sources += [
        root / name
        for name in (
            "docs/unitary-native/szvav-transport.md",
            "docs/unitary-native/transport.md",
            "docs/evidence/szvav-native-hand-authority-20261216/CURRENT.json",
            "docs/evidence/szvav-native-hand-authority-20261216/v2/_generated/freeze.json",
            "docs/unitary-native/_generated/szvav-hand-v2/manifest.json",
            "docs/unitary-native/_generated/szvav-hand-v2/source-pins.json",
            "docs/evidence/szvav-additive-admission-audit-20261216/_generated/inventory.json",
        )
    ]
    contracts: list[Contract] = []
    for path in sorted(set(sources)):
        relative = path.relative_to(root.resolve()).as_posix()
        body = path.read_bytes()
        public["_szvav-contracts/" + relative] = body
        contracts.append(
            dict(
                path=relative,
                url="./vectors/_szvav-contracts/" + relative,
                sha256=hashlib.sha256(body).hexdigest(),
            )
        )
    result = Presentation(
        legacyConditionCount=len(list(card.parent.glob("vectors/*/case.json"))),
        profileId=PROFILE,
        authorityId=AUTHORITY,
        stateScope="derived-only-v1",
        examples=examples,
        contracts=contracts,
    )
    public[f"{rule_id}/native/index.json"] = (
        json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    ).encode()
    return result
