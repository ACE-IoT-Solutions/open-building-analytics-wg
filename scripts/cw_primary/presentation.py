"""Publish original hand-case bytes for read-only condenser-water learning pages."""

from pathlib import Path

from conformance.condenser_water_protocol import KINDS, RULES, membership
from scripts.minimum_oa.validate import checked, loads


def presentation(root: Path, card_path: Path, public: dict):
    card = loads(card_path.read_bytes())
    if card["id"] not in RULES:
        raise ValueError("Unknown condenser-water presentation identity")
    manifest, _ = membership(root)
    cases = [row for row in manifest["cases"] if row["ruleId"] == card["id"]]
    if len(cases) != 7 or {row["kind"] for row in cases} != KINDS:
        raise ValueError("Condenser-water presentation requires seven original kinds")
    examples = []
    for case in cases:
        files = []
        for kind in ("case", "request", "expected"):
            reference = case[kind]
            name = kind + ".json"
            destination = f"{card['id']}/native/{case['caseId']}/{name}"
            raw = checked(root, reference, False)
            if destination in public and public[destination] != raw:
                raise ValueError("Conflicting condenser-water download")
            public[destination] = raw
            files.append(
                {"name": name, "url": "./vectors/" + destination, "sha256": reference["sha256"]}
            )
        examples.append({"id": case["caseId"], "kind": case["kind"], "files": files})
    flow = loads((card_path.parent / "figures/source-flow.json").read_bytes())
    if (
        flow.get("kind") != "source-flow"
        or not isinstance(flow.get("steps"), list)
        or not flow["steps"]
        or not all(isinstance(step, str) for step in flow["steps"])
        or not isinstance(flow.get("disclosure"), str)
    ):
        raise ValueError("Invalid condenser-water teaching flow")
    return {"profileId": manifest["profileId"], "examples": examples, "flow": flow}
