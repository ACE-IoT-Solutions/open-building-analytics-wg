"""Copy-only expansion of already frozen VPACC supplemental hand literals."""

import argparse
import copy
import hashlib
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[4]
PACKAGE = Path(__file__).resolve().parents[1]


def expand(chunks: list[dict]) -> list:
    result = []
    for chunk in chunks:
        if set(chunk) == {"values"}:
            result.extend(copy.deepcopy(chunk["values"]))
        elif set(chunk) == {"repeat", "count"}:
            assert isinstance(chunk["count"], int) and chunk["count"] >= 0
            result.extend(copy.deepcopy(chunk["repeat"]) for _ in range(chunk["count"]))
        else:
            raise ValueError("Only explicit literal value lists and repeats are admitted")
    return result


def materialize(record: dict) -> tuple[dict, dict]:
    frame: dict[str, Any]
    source = record["input"]
    if set(source) == {"poisonFrame"}:
        frame = copy.deepcopy(source["poisonFrame"])
    else:
        assert set(source) == {"timestamps", "columnsRle", "equipment_idsRle"}
        frame = {
            "timestamps": copy.deepcopy(source["timestamps"]),
            "columns": {key: expand(value) for key, value in source["columnsRle"].items()},
            "equipment_ids": expand(source["equipment_idsRle"]),
        }
        assert all(len(value) == len(frame["timestamps"]) for value in frame["columns"].values())
        assert len(frame["equipment_ids"]) == len(frame["timestamps"])
    request = {key: copy.deepcopy(record[key]) for key in ["ruleId", "params", "vpaccBinding"]}
    request["frame"] = frame
    expected = copy.deepcopy(record["expected"])
    for key in ["raw", "confirmed"]:
        expected[key] = expand(expected[key]) if expected[key] else []
    for key, value in expected["diagnostics"].items():
        if isinstance(value, list):
            expected["diagnostics"][key] = expand(value) if value else []
    return request, expected


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    options = parser.parse_args()
    freeze = json.loads((PACKAGE / "hand-freeze.json").read_text())
    assert freeze["supplementMaterializationRun"] is False
    for name, digest in freeze["files"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name
    records = sorted((PACKAGE / "hand").glob("*.json"))
    assert len(records) == 12
    for path in records:
        request, expected = materialize(json.loads(path.read_text()))
        for kind, value in [("input", request), ("expected", expected)]:
            target = PACKAGE / "_generated" / kind / path.name
            payload = json.dumps(value, indent=2, allow_nan=False) + "\n"
            if options.check:
                assert target.read_text() == payload, str(target)
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(payload)
    print("12 frozen hand inputs/outcomes: literal expansion exact; no numerical evaluator")


if __name__ == "__main__":
    main()
