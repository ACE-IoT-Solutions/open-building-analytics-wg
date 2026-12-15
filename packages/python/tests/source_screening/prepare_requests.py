"""Copy frozen CSV observations into typed requests; never evaluate or write expectations."""

import csv
import hashlib
import json
from pathlib import Path
from open_building_analytics.source_screening.frame import ASCII_NUMBER

ROOT = Path(__file__).resolve().parents[4]


def main():
    custody = json.loads(
        (ROOT / "docs/evidence/source-screening-native-admission/fixture-custody.json").read_text()
    )
    requests = []
    for record in custody["fixtures"]:
        path = ROOT / record["path"]
        for name, digest in record["files"].items():
            assert hashlib.sha256((path / name).read_bytes()).hexdigest() == digest
        case = json.loads((path / "case.json").read_text())
        with (path / "input.csv").open(newline="", encoding="utf-8") as stream:
            reader = csv.DictReader(stream)
            rows = list(reader)
            headers = reader.fieldnames
            assert headers and len(headers) == len(set(headers))
        columns = {name: [] for name in headers if name != "timestamp_utc"}
        for row in rows:
            assert None not in row and all(value is not None for value in row.values())
            for name in columns:
                token = row[name]
                if name == "equipment_id":
                    value = token
                else:
                    token = token.strip()
                    value = float(token) if ASCII_NUMBER.fullmatch(token) else None
                columns[name].append(value)
        requests.append(
            {
                "ruleId": case["ruleId"],
                "caseId": case["id"],
                "origin": record["path"],
                "input": {
                    "timestamps": [{"kind": "Utc", "value": row["timestamp_utc"]} for row in rows],
                    "columns": columns,
                },
                "params": {**case["params"], "pollSeconds": case["pollSeconds"]},
                "screeningBinding": case["binding"],
                "expectedPath": record["path"] + "/expected.json",
                "expectedSha256": record["files"]["expected.json"],
            }
        )
    assert len(requests) == len({r["origin"] for r in requests}) == 183
    output = ROOT / "docs/evidence/source-screening-native-admission/_generated/requests.jsonl"
    output.write_text("".join(json.dumps(r, allow_nan=False) + "\n" for r in requests))
    print(
        json.dumps(
            {
                "requests": len(requests),
                "outputSha256": hashlib.sha256(output.read_bytes()).hexdigest(),
                "expectedWrites": False,
            }
        )
    )


if __name__ == "__main__":
    main()
