"""Copy independently authored literal/RLE facts; contains no detector stage logic."""

from copy import deepcopy
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent


def expand(runs, count):
    rows = [None] * count
    for run in runs:
        for index in range(run["from"], run["until"]):
            assert rows[index] is None
            rows[index] = deepcopy(run["value"])
    assert all(value is not None for value in rows)
    return rows


def timestamp(seconds):
    # Formatting authored clock facts, never evaluating a detector clock policy.
    return (
        (datetime(1970, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=seconds))
        .isoformat(timespec="microseconds")
        .replace("+00:00", "Z")
    )


def build(record):
    stamps = [timestamp(value) for value in record["clockSeconds"]]
    n = len(stamps)
    inputs = expand(record["inputRuns"], n)
    originals = expand(record["originalRuns"], n)
    keys = list(inputs[0])
    assert all(list(row) == keys for row in inputs)
    request = {
        **record["requestHeader"],
        "timestampsUtc": stamps,
        "columns": {key: [row[key] for row in inputs] for key in keys},
    }
    means = list(originals[0]["processedMeans"])
    assert all(list(row["processedMeans"]) == means for row in originals)
    segments = []
    for run in record["segmentRuns"]:
        for index in range(run["rowsFrom"], run["rowsUntil"]):
            segments.append({"sourceRow": index, **deepcopy(run["value"])})
    expected = {
        "transportId": request["transportId"],
        "policyId": request["policyId"],
        "ruleId": record["ruleId"],
        "equipmentId": request["equipmentId"],
        "result": {
            "policyId": request["policyId"],
            **{
                key: [row[key] for row in originals]
                for key in ("raw", "unsuppressedConfirmed", "confirmed")
            },
            "summary": record["literalSummary"],
        },
        "trace": {
            "timestampUtc": stamps,
            **{
                key: [row[key] for row in originals]
                for key in (
                    "state",
                    "transitionCount",
                    "rawReason",
                    "operatorSuppression",
                    "heldSeconds",
                )
            },
            "processedMeans": {
                key: [row["processedMeans"][key] for row in originals] for key in means
            },
            "segments": segments,
        },
    }
    return request, expected


def main():
    out = BASE / "_generated/full-responses"
    out.mkdir(parents=True, exist_ok=True)
    for path in sorted((BASE / "hand").glob("*.json")):
        record = json.loads(path.read_text())
        request, expected = build(record)
        folder = out / record["id"]
        folder.mkdir(exist_ok=True)
        (folder / "request.json").write_text(json.dumps(request, separators=(",", ":")) + "\n")
        (folder / "expected.json").write_text(json.dumps(expected, separators=(",", ":")) + "\n")
    print("42 literal/RLE hand records expanded; no detector/classifier/timer/summary evaluated")


if __name__ == "__main__":
    main()
