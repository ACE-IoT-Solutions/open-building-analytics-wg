"""Additive v2 derived-state native authority; legacy/provided-state scope stays separate."""

import hashlib
import json
from pathlib import Path

from conformance.unitary_fcu import compare

BASE = Path("docs/unitary-native/_generated/szvav-hand-v2")
MANIFEST_SHA256 = "33f74dbf623006307056d6614f61f2fbb43e055cc913f1c35cd26090ee294e4b"
IDS = tuple(f"g36.szvav.fc{i:02}" for i in range(2, 16))


def authority_paths(root: Path):
    """Verify immutable current-v2 freeze and every source witness before evaluation."""
    current_path = root / "docs/evidence/szvav-native-hand-authority-20261216/CURRENT.json"
    current = json.loads(current_path.read_bytes())
    freeze_path = root / current["freezePath"]
    freeze_body = freeze_path.read_bytes()
    if hashlib.sha256(freeze_body).hexdigest() != (
        "c978e27f6d04e0213add2da2ab3a32d2ea812e536b924528e441380a4c227b99"
    ):
        raise ValueError("SZVAV current authority freeze differs")
    freeze = json.loads(freeze_body)
    paths = [current_path, freeze_path]
    pins = dict(freeze["files"])
    for record in json.loads((root / BASE / "source-pins.json").read_bytes())["sources"]:
        pins[record["path"]] = record["sha256"]
    for name, digest in pins.items():
        path = root / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"SZVAV source authority differs: {name}")
        paths.append(path)
    return paths


def cases(root: Path, rule_id: str | None = None):
    """Verify all 759 case assets before yielding original complete envelopes."""
    authority_paths(root)
    body = (root / BASE / "manifest.json").read_bytes()
    if hashlib.sha256(body).hexdigest() != MANIFEST_SHA256:
        raise ValueError("SZVAV v2 manifest digest differs")
    records = json.loads(body)["cases"]
    if len(records) != 253 or len({r["id"] for r in records}) != 253:
        raise ValueError("SZVAV v2 case inventory differs")
    if rule_id is not None and rule_id not in IDS:
        raise ValueError("Unknown SZVAV identity")
    checked = []
    for record in records:
        folder = root / BASE / "cases" / record["id"]
        assets: dict[str, bytes] = {}
        for name, digest in record["files"].items():
            data = (folder / (name + ".json")).read_bytes()
            if hashlib.sha256(data).hexdigest() != digest:
                raise ValueError(f"SZVAV v2 asset differs: {record['id']}/{name}")
            assets[name] = data
        answer = json.loads(assets["expected"])
        if answer["ruleId"] not in IDS:
            raise ValueError("SZVAV v2 identity differs")
        checked.append(
            dict(
                id=record["id"],
                ruleId=answer["ruleId"],
                request=assets["request"].decode(),
                expected=answer,
            )
        )
    yield from (r for r in checked if rule_id is None or r["ruleId"] == rule_id)


__all__ = ["cases", "compare", "IDS"]


def native_cases(root: Path, rule_id: str):
    """Verify additive native copies; do not substitute the legacy matrix contract."""
    folder = root / "rules/g36.szvav" / rule_id.rsplit(".", 1)[1] / "native-vectors"
    originals = {case["id"]: case for case in cases(root, rule_id)}
    paths = sorted(folder.glob("*/authority.json"))
    if {p.parent.name for p in paths} != originals.keys():
        raise ValueError("SZVAV native authority membership differs")
    for path in paths:
        identity = path.parent.name
        source = root / BASE / "cases" / identity
        for name in ("request", "expected", "authority"):
            if (path.parent / (name + ".json")).read_bytes() != (
                source / (name + ".json")
            ).read_bytes():
                raise ValueError("SZVAV native asset differs")
        yield {**originals[identity], "id": "native:" + identity}
