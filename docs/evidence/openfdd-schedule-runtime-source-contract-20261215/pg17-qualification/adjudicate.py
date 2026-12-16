"""Compare already-frozen first source observations against unchanged hand answers."""

import argparse
import json
from fractions import Fraction
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--expanded", type=Path, required=True)
    parser.add_argument("--observations", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    differences, comparisons, summaries, traces = [], 0, 0, 0
    for index in sorted((args.expanded / "index").glob("*.json")):
        for member in json.loads(index.read_text())["members"]:
            if member["outcome"] != "success":
                continue
            case = args.observations / "cases" / member["id"]
            original = json.loads((case / "first-original.json").read_text())
            answer = json.loads((args.expanded / member["answer"]).read_text())["expectation"]
            if "rows" not in original:
                differences.append(
                    {"id": member["id"], "field": "source_execution", "actual": original}
                )
                continue
            assert len(original["rows"]) == 1
            actual = dict(zip(original["columns"], original["rows"][0], strict=True))
            for field, expected in answer["summaryExactRationals"].items():
                comparisons += 1
                observed = actual[field]
                if expected is None or field == "assessment":
                    equal = observed == expected
                else:
                    equal = abs(Fraction(str(observed)) - Fraction(expected)) <= Fraction(1, 10**9)
                if not equal:
                    differences.append(
                        {
                            "id": member["id"],
                            "field": field,
                            "actual": observed,
                            "frozenHand": expected,
                        }
                    )
            summaries += 1
            if "traceExactRationals" not in answer:
                continue
            observation = json.loads((case / "first-trace.json").read_text())
            if "rows" not in observation:
                differences.append(
                    {"id": member["id"], "field": "trace_projection", "actual": observation}
                )
                continue
            rows = observation["rows"]
            fields = {
                "raw": [bool(row[1]) for row in rows],
                "confirmed": [bool(row[2]) for row in rows],
                "heldSeconds": [str(row[3]) for row in rows],
                "countedSeconds": [str(row[4]) for row in rows],
            }
            for field, expected in answer["traceExactRationals"].items():
                comparisons += 1
                observed = fields[field]
                equal = (
                    observed == expected
                    if field in ("raw", "confirmed")
                    else (
                        [Fraction(value) for value in observed]
                        == [Fraction(value) for value in expected]
                    )
                )
                if not equal:
                    differences.append(
                        {
                            "id": member["id"],
                            "field": field,
                            "actual": observed,
                            "frozenHand": expected,
                        }
                    )
            traces += 1
    with args.output.open("x") as stream:
        json.dump(
            {
                "summaries": summaries,
                "traces": traces,
                "comparisons": comparisons,
                "differences": differences,
            },
            stream,
            indent=2,
        )
        stream.write("\n")


if __name__ == "__main__":
    main()
