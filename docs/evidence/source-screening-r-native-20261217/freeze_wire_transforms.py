"""Freeze input transforms with source-invariant expected bodies; call no evaluator."""

import copy
import csv
import hashlib
import io
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DESTINATION = HERE / "_generated/wire-transforms"
EPOCH = datetime(1970, 1, 1, tzinfo=UTC)
INDEX = ROOT / "docs/evidence/source-screening-native-admission/_generated/requests.jsonl"


def tick(text):
    delta = datetime.fromisoformat(text.replace("Z", "+00:00")) - EPOCH
    return delta.days * 86_400_000_000 + delta.seconds * 1_000_000 + delta.microseconds


def main():
    DESTINATION.mkdir(exist_ok=False)
    requests = [json.loads(line) for line in INDEX.read_text().splitlines()]
    records = []

    def save(original, request, variant, basis, routes=("json", "csv"), error=None):
        expected = ROOT / original["expectedPath"]
        assert hashlib.sha256(expected.read_bytes()).hexdigest() == original["expectedSha256"]
        entry = {
            "ruleId": original["ruleId"],
            "variant": variant,
            "sourceCase": original["caseId"],
            "basis": basis,
            "request": request,
            "routes": list(routes),
        }
        if error is None:
            entry.update(
                expectedPath=original["expectedPath"], expectedSha256=original["expectedSha256"]
            )
        else:
            entry["expectedError"] = error
        if "csv" in routes:
            columns = request["input"]["columns"]
            stream = io.StringIO(newline="")
            writer = csv.writer(stream)
            writer.writerow(["timestamp_utc", *columns])
            for i, stamp in enumerate(request["input"]["timestamps"]):
                text = stamp["value"]
                if stamp["kind"] == "Microseconds":
                    text = (
                        (EPOCH + timedelta(microseconds=text))
                        .isoformat(timespec="microseconds")
                        .replace("+00:00", "Z")
                    )
                assert stamp["kind"] in {"Utc", "Microseconds"}
                writer.writerow([text, *(values[i] for values in columns.values())])
            path = DESTINATION / f"{original['ruleId']}-{variant}.csv"
            path.write_bytes(stream.getvalue().encode("utf-8"))
            entry["csv"] = str(path.relative_to(ROOT))
            entry["csvSha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
        records.append(entry)

    def body(original):
        return copy.deepcopy(
            {key: original[key] for key in ("input", "params", "screeningBinding")}
        )

    for rule_id in sorted({request["ruleId"] for request in requests}):
        modern = next(
            q
            for q in requests
            if q["ruleId"] == rule_id and q["caseId"] == "modern-microsecond-holds"
        )
        offsets = [
            tick(s["value"]) - tick(modern["input"]["timestamps"][0]["value"])
            for s in modern["input"]["timestamps"]
        ]
        assert offsets == [0, 1, 2]
        for label, start in [
            ("calendar-minimum", -62_135_596_800_000_000),
            ("calendar-maximum", 253_402_300_799_999_999 - offsets[-1]),
        ]:
            request = body(modern)
            request["input"]["timestamps"] = [
                {"kind": "Microseconds", "value": start + offset} for offset in offsets
            ]
            save(
                modern,
                request,
                label,
                "Exact common clock translation preserves rows/holds/gaps; the source fold "
                "and five result fields own no absolute clock. No floating conversion.",
            )
        for label in ("nul-identity-provenance", "nul-extra-header"):
            request = body(modern)
            if label == "nul-identity-provenance":
                request["screeningBinding"]["equipmentId"] = "\0"
                request["screeningBinding"]["resolvedProofProvenance"] = "p\0"
                request["input"]["columns"]["equipment_id"] = ["\0"] * 3
            else:
                request["input"]["columns"]["extra\0sensor"] = [1, 1, 1]
            save(
                modern,
                request,
                label,
                "Strict identities remain equal and nonblank; an unmapped extra column is "
                "not a scientific operand. Every sensor, parameter and interval is unchanged.",
            )
        equality = next(
            q for q in requests if q["ruleId"] == rule_id and q["caseId"] == "comparison-equality"
        )
        request = body(equality)
        values = [tick(stamp["value"]) for stamp in request["input"]["timestamps"]]
        assert all(value % 1_000_000 == 0 and abs(value // 1_000_000) < 2**32 for value in values)
        request["input"]["timestamps"] = [
            {"kind": "Seconds", "value": value // 1_000_000} for value in values
        ]
        save(
            equality,
            request,
            "integer-seconds",
            "Whole binary64 seconds here map uniquely to the identical exact microsecond "
            "ticks; neighbouring microseconds have distinct coordinates.",
            routes=("json",),
        )
        for label, labels in [
            ("numeric-label-kind", [123] * 3),
            ("unicode-not-normalized", ["e\u0301"] * 3),
        ]:
            request = body(modern)
            request["screeningBinding"]["equipmentId"] = (
                "123" if label == "numeric-label-kind" else "é"
            )
            request["input"]["columns"]["equipment_id"] = labels
            save(
                modern,
                request,
                label,
                "Source equipment identity is strict text equality, with no numeric coercion "
                "or Unicode normalization.",
                routes=("json",),
                error={"code": "invalid_input", "path": "/columns/equipment_id"},
            )
        omitted = next(
            q
            for q in requests
            if q["ruleId"] == rule_id and q["caseId"] == "omitted-confirmation-default"
        )
        definition = json.loads(
            (ROOT / "packages/r/inst/source-screening" / f"{rule_id[8:]}.json").read_text()
        )
        defaults = {entry["name"]: entry["default"] for entry in definition["parameters"]}
        assert all(value == defaults[key] for key, value in omitted["params"].items())
        for label, params in [("null-default-params", None), ("empty-default-params", {})]:
            request = body(omitted)
            request["params"] = params
            save(
                omitted,
                request,
                label,
                "Source parameters(None) and an empty mapping select the identical declared "
                "defaults; the original witness has only default-valued overrides.",
            )
    assert len(records) == 54
    (DESTINATION / "controls.json").write_text(
        json.dumps(
            {
                "format": "r-screening-source-invariant-wire-transforms-v1",
                "sourceIndexSha256": hashlib.sha256(INDEX.read_bytes()).hexdigest(),
                "records": records,
                "evaluatorsRun": False,
                "expectedFaultBodiesGenerated": False,
            },
            indent=2,
        )
        + "\n"
    )
    print(f"Frozen {len(records)} input transforms; original expected bodies unchanged")


if __name__ == "__main__":
    main()
