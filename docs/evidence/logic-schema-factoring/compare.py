"""Reproduce schema-only controls and bounded timings; never evaluate a fault predicate."""

import argparse
import json
from pathlib import Path
import subprocess
import sys
import time
from typing import Any, cast

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[3]
EVIDENCE = Path(__file__).parent
# jsonschema creates this concrete class dynamically; its stubs expose a protocol.
VALIDATOR_CLASS = cast(Any, Draft202012Validator)


def observe(schema_path, logic):
    validator = VALIDATOR_CLASS(json.loads(schema_path.read_text()))
    start = time.perf_counter()
    valid = not list(validator.iter_errors(logic))
    return {"valid": valid, "seconds": time.perf_counter() - start}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--include-old", action="store_true")
    parser.add_argument("--card-budget", type=float, default=5)
    parser.add_argument("--worker", nargs=2)
    args = parser.parse_args()
    if args.worker:
        schema, card = map(Path, args.worker)
        print(json.dumps(observe(schema, json.loads(card.read_text())["logic"])))
        return
    schemas = {"new": ROOT / "spec/logic.schema.json"}
    if args.include_old:
        schemas["old"] = EVIDENCE / "old-logic.schema.json"
    result = {}
    controls = json.loads((EVIDENCE / "preauthored-controls.json").read_text())
    for name, schema in schemas.items():
        validator = VALIDATOR_CLASS(json.loads(schema.read_text()))
        start = time.perf_counter()
        for control in controls:
            assert validator.is_valid(control["logic"]) is control["valid"], control["id"]
        rows = []
        control_seconds = time.perf_counter() - start
        for card in sorted((ROOT / "rules").glob("*/*/card.yaml")):
            try:
                run = subprocess.run(
                    [sys.executable, __file__, "--worker", str(schema), str(card)],
                    check=True,
                    capture_output=True,
                    text=True,
                    timeout=args.card_budget,
                )
                row = json.loads(run.stdout)
                assert row["valid"], card
            except subprocess.TimeoutExpired:
                row = {"completed": False, "budgetSeconds": args.card_budget}
            rows.append({"ruleId": json.loads(card.read_text())["id"], **row})
        result[name] = {"controlSeconds": control_seconds, "cards": rows}
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
