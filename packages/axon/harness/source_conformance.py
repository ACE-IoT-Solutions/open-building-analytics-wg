"""Frozen Source corpus comparison and trace transport; all FDD evaluation is native Axon."""

import fnmatch
import json
import struct
from pathlib import Path
from typing import Any

from packages.axon.harness.source_api import source_rule_ids, execute_cards
from packages.axon.harness.source_transport import PACKAGE, SourceError, csv_input


def compare(actual: Any, expected: Any, path: str = "") -> list[str]:
    if isinstance(expected, dict):
        if not isinstance(actual, dict) or actual.keys() != expected.keys():
            return [path + ":object-shape"]
        return [
            error
            for key, value in expected.items()
            for error in compare(actual[key], value, path + "/" + key)
        ]
    if isinstance(expected, list):
        if not isinstance(actual, list) or len(actual) != len(expected):
            return [path + ":array-shape"]
        return [
            error
            for index, value in enumerate(expected)
            for error in compare(actual[index], value, path + "/" + str(index))
        ]
    if isinstance(expected, bool):
        return [] if type(actual) is bool and actual is expected else [path]
    if isinstance(expected, (int, float)):
        return (
            []
            if type(actual) in (int, float)
            and struct.pack(">d", float(actual)) == struct.pack(">d", float(expected))
            else [path]
        )
    return [] if type(actual) is type(expected) and actual == expected else [path]


def run_source(repository: Path, selected: set[str], pattern: str = "*") -> list[dict[str, Any]]:
    available = source_rule_ids()
    cases = []
    for path in sorted((repository / "rules/openfdd").glob("*/card.yaml")):
        card = json.loads(path.read_text())
        rule = card["id"]
        if rule not in selected or rule not in available or not fnmatch.fnmatchcase(rule, pattern):
            continue
        for case_path in sorted(path.parent.glob("vectors/*/case.json")):
            case = json.loads(case_path.read_text())
            parameters = dict(case["params"])
            if case["pollSeconds"] is not None:
                parameters["pollSeconds"] = case["pollSeconds"]
            cases.append(
                (
                    rule,
                    case,
                    json.loads((case_path.parent / "expected.json").read_text()),
                    {
                        "card": card,
                        "input": csv_input(case_path.parent / "input.csv"),
                        "params": parameters,
                    },
                )
            )
    if not cases:
        raise SourceError("not_implemented", "No Source cases matched")
    identities = [(rule, case["id"]) for rule, case, _, _ in cases]
    if len(set(identities)) != len(identities):
        raise SourceError("invalid_input", "Duplicate Source case identities")
    traces = []
    rows = []
    for start in range(0, len(cases), 20):
        chunk = cases[start : start + 20]
        actual = execute_cards([request for _, _, _, request in chunk], repository)
        for (rule, case, expected, _), (default, captured) in zip(chunk, actual, strict=True):
            errors = compare(default, expected)
            errors += compare({key: captured.get(key) for key in expected}, expected)
            if captured.get("sourceExecution", {}).get("version") != "oba-source-execution-v1":
                errors.append("sourceExecution/version")
            if any(
                not isinstance(series, list)
                or any(value is not None and type(value) not in (int, float) for value in series)
                for series in captured.get("diagnostics", {}).values()
            ):
                errors.append("diagnostics/numeric-shape")
            rows.append(
                {
                    "ruleId": rule,
                    "caseId": case["id"],
                    "level": 2,
                    "pass": not errors,
                    "differences": errors,
                    "implementationVersion": "0.3.0",
                    "runtimeVersion": "Haxall4.0.7/Fantom1.0.84.4007",
                }
            )
            traces.append(
                {"ruleId": rule, "caseId": case["id"], "default": default, "captured": captured}
            )
    target = PACKAGE / "build/generated/source-actual.jsonl"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        "".join(
            json.dumps(record, separators=(",", ":"), allow_nan=False) + "\n" for record in traces
        )
    )
    return rows
