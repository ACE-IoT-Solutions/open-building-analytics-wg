"""Read literal C6 rows/RLE and verify byte custody; never evaluate a condition."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path

LIMIT = 1_000_000  # Metadata-tool expansion budget, not a scientific runtime limit.


def literal_input(case):
    """Project declared input clocks and values only, retaining text identities."""
    data = case["input"]
    if "rows" in data:
        if len(data["rows"]) > LIMIT:
            raise ValueError("C6 metadata input exceeds tool expansion budget")
        return deepcopy(data)
    if sum(block["repeat"] for block in data["blocks"]) > LIMIT:
        raise ValueError("C6 metadata input exceeds tool expansion budget")
    rows = []
    for block in data["blocks"]:
        start, step = int(block["startMicroseconds"]), int(block["stepMicroseconds"])
        for index in range(block["repeat"]):
            rows.append(
                {
                    "epochMicroseconds": str(start + index * step),
                    "values": deepcopy(block["values"]),
                }
            )
    return {"columns": list(data["columns"]), "rows": rows}


def fixture_records(root, condition_id):
    path = root / "spec/aircx/vector-custody" / f"{condition_id}.json"
    return json.loads(path.read_text())["vectors"]


def custody_errors(card_path: Path, root: Path):
    card = json.loads(card_path.read_text())
    expected = {r["id"]: r for r in fixture_records(root, card["id"])}
    actual = {p.parent.name: p for p in card_path.parent.glob("vectors/*/case.json")}
    errors = []
    if set(expected) != set(actual):
        errors.append("C6 fixture set differs from the immutable hand-corpus selection")
    for identifier in sorted(expected.keys() & actual.keys()):
        folder = actual[identifier].parent
        for filename in ("case.json", "expected.json"):
            path = folder / filename
            if (
                not path.is_file()
                or hashlib.sha256(path.read_bytes()).hexdigest() != expected[identifier][filename]
            ):
                errors.append(f"{identifier}/{filename}: differs from frozen literal bytes")
    return errors


def readonly_vectors(card_path):
    """Compact presentation payload, with original case/expected objects unchanged."""
    return [
        {
            "case": json.loads(p.read_text()),
            "expected": json.loads((p.parent / "expected.json").read_text()),
        }
        for p in sorted(card_path.parent.glob("vectors/*/case.json"))
    ]
