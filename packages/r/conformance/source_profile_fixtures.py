"""Shared literal source decoder/comparator only; never import or call an evaluator."""

import argparse
import hashlib
import json
from pathlib import Path
import sys


COUNTS = {
    "openfdd.sched-1": 109,
    "openfdd.sched-247": 118,
    "openfdd.sched-motor-offhrs": 147,
    "openfdd.short-cycle": 151,
    "openfdd.reset-1": 43,
    "openfdd.trim-1": 27,
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def freeze(root, selected):
    sys.path.insert(0, str(root))
    from conformance import reset_trim, schedule_runtime

    records, pins = [], {}
    for name in ("conformance/schedule_runtime.py", "conformance/reset_trim.py"):
        pins[name] = sha(root / name)
    pins[Path(__file__).resolve().relative_to(root).as_posix()] = sha(Path(__file__))
    for path in schedule_runtime.authority_paths(root):
        pins[path.relative_to(root).as_posix()] = sha(path)
    for rule in selected:
        directory = root / "rules/openfdd" / rule.removeprefix("openfdd.") / "vectors"
        schedule = rule not in reset_trim.RULES
        if not schedule:
            membership = (
                root
                / "spec/profiles"
                / reset_trim.PROFILE
                / (rule.removeprefix("openfdd.") + "-corpus.json")
            )
            pins[membership.relative_to(root).as_posix()] = sha(membership)
        paths = sorted(directory.glob("*/request.json" if schedule else "*/case.json"))
        assert len(paths) == COUNTS[rule], (rule, len(paths))
        for path in paths:
            if schedule:
                item = schedule_runtime.decode_case(path, rule, root=root)
                assert item["request"].encode() == path.read_bytes()
            else:
                case = reset_trim.decode_case(path, rule, root=root)
                item = {
                    "id": case["case_id"],
                    "request": reset_trim.request_json(path, rule, root=root),
                    "expected": case["expected"],
                }
            for literal in path.parent.iterdir():
                if literal.is_file():
                    pins[literal.relative_to(root).as_posix()] = sha(literal)
            records.append(
                {
                    "ruleId": rule,
                    "caseId": item["id"],
                    "request": item["request"],
                    "expected": item["expected"],
                }
            )
    assert len({(r["ruleId"], r["caseId"]) for r in records}) == len(records)
    return {"format": "r-original-source-fixtures-v1", "sourceFiles": pins, "records": records}


def compare(root, frozen, actual):
    sys.path.insert(0, str(root))
    from conformance import reset_trim, schedule_runtime

    assert frozen["format"] == "r-original-source-fixtures-v1"
    for name, expected in frozen["sourceFiles"].items():
        assert sha(root / name) == expected, name
    wanted = {(r["ruleId"], r["caseId"]): r for r in frozen["records"]}
    observed = {}
    for record in actual:
        key = record["ruleId"], record["caseId"]
        assert key not in observed and key in wanted, key
        observed[key] = record
    assert observed.keys() == wanted.keys()
    results = []
    for key, expected in wanted.items():
        record = observed[key]
        assert record["request"] == expected["request"], key
        body = schedule_runtime.loads(record["rawJson"])
        comparator = reset_trim.compare if key[0] in reset_trim.RULES else schedule_runtime.compare
        differences = comparator(body, expected["expected"])
        results.append(
            {
                "ruleId": key[0],
                "caseId": key[1],
                "differences": differences,
                "pass": not differences,
            }
        )
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("freeze", "compare"))
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--rule", action="append", choices=tuple(COUNTS))
    parser.add_argument("--frozen", type=Path)
    parser.add_argument("--actual", type=Path)
    args = parser.parse_args()
    root = args.root.resolve(strict=True)
    if args.mode == "freeze":
        result = freeze(root, args.rule or list(COUNTS))
    else:
        if args.frozen is None or args.actual is None:
            parser.error("compare requires --frozen and --actual")
        result = compare(
            root,
            json.loads(args.frozen.read_bytes()),
            [json.loads(line) for line in args.actual.read_text().splitlines()],
        )
    with args.out.open("x", encoding="utf-8") as output:
        json.dump(result, output, allow_nan=False, ensure_ascii=True, separators=(",", ":"))
        output.write("\n")


if __name__ == "__main__":
    main()
