"""Publish literal CHW source cases and original figures without evaluating them."""

import hashlib
import json
from pathlib import Path


def presentation(card_path: Path, public: dict):
    card = json.loads(card_path.read_text())
    profile = card["pipeline"]["chilledWaterLowDelta"]["profileId"]
    examples = []
    for case_path in sorted(card_path.parent.glob("native-vectors/*/case.json")):
        case = json.loads(case_path.read_text())
        if case["id"] != case_path.parent.name or case["profileId"] != profile:
            raise ValueError(f"CHW source case identity differs: {case_path}")
        files = []
        for name in ("case.json", "request.json", "expected.json"):
            raw = (case_path.parent / name).read_bytes()
            base = f"{card['id']}/native/{case['id']}/{name}"
            public[base] = raw
            files.append(
                {
                    "name": name,
                    "url": f"./vectors/{base}",
                    "sha256": hashlib.sha256(raw).hexdigest(),
                }
            )
        examples.append({"id": case["id"], "kind": case["kind"], "files": files})
    if len(examples) != 66:
        raise ValueError("CHW source presentation requires the closed 66-case corpus")
    figures = []
    for entry in card["figures"]:
        if entry["kind"] not in {"logic", "timing"}:
            continue
        figure = json.loads((card_path.parent / entry["path"]).read_text())
        figures.append(
            {
                "kind": entry["kind"],
                "title": figure["title"],
                "alt": figure["alt"],
                "graph": {key: figure[key] for key in ("nodes", "edges")},
            }
        )
    return {"profileId": profile, "examples": examples, "figures": figures}
