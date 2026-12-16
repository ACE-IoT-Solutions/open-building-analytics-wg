"""Reuse the unchanged literal copier; overlay explicitly authored numeric token bytes."""

import importlib.util
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
OLD = BASE.parent / "fcu-full-native-hand-20261215/expand.py"


def main():
    spec = importlib.util.spec_from_file_location("frozen_hand_copier", OLD)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    out = BASE / "_generated/full-responses"
    out.mkdir(parents=True, exist_ok=True)
    for path in sorted((BASE / "hand").glob("*.json")):
        record = json.loads(path.read_text())
        request, expected = module.build(record)
        raw = json.dumps(request, separators=(",", ":"))
        for column, tokens in record["literalColumnTokens"].items():
            assert len(tokens) == len(request["columns"][column])
            before = (
                json.dumps(column)
                + ":"
                + json.dumps(request["columns"][column], separators=(",", ":"))
            )
            after = json.dumps(column) + ":[" + ",".join(tokens) + "]"
            assert raw.count(before) == 1
            raw = raw.replace(before, after)
        if record["literalWindowTokens"]:
            windows = request["measurementWindowsSeconds"]
            before = '"measurementWindowsSeconds":' + json.dumps(windows, separators=(",", ":"))
            after = (
                '"measurementWindowsSeconds":{'
                + ",".join(
                    json.dumps(key) + ":" + record["literalWindowTokens"][key] for key in windows
                )
                + "}"
            )
            assert raw.count(before) == 1
            raw = raw.replace(before, after)
        folder = out / record["id"]
        folder.mkdir(exist_ok=True)
        # Never parse/redump the raw request after lexical overlays.
        (folder / "request.json").write_text(raw + "\n")
        (folder / "expected.json").write_text(json.dumps(expected, separators=(",", ":")) + "\n")
    print("Five literal boundary envelopes expanded; no scientific stage evaluated")


if __name__ == "__main__":
    main()
