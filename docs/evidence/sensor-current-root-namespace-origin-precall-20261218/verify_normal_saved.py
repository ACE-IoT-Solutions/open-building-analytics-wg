"""SAVED ONLY: complete postchecks without loading pickle or importing the SDK."""

import hashlib
import json
from pathlib import Path
import sys


def main():
    import jsonschema

    here = Path(__file__).resolve().parent
    old = here.parent / "sensor-current-root-consumer-precall-20261218"
    plan = json.loads((old / "_generated/plan.json").read_bytes())
    actual = Path(plan["target"]) / "actual-normal-first"
    out = Path(sys.argv[1])
    out.mkdir(exist_ok=False)
    expected = plan["consumers"]["normal"]
    report = json.loads((actual / "report.json").read_bytes())
    schema = json.loads((Path(plan["context"]) / "conformance/results.schema.json").read_bytes())
    jsonschema.validate(report, schema)
    assert [
        {"ruleId": row["ruleId"], "caseId": row["caseId"]} for row in report["results"]
    ] == expected["membership"]
    assert (
        len(report["results"]) == 3405 and len({row["ruleId"] for row in report["results"]}) == 97
    )
    assert all(row["pass"] and not row["differences"] for row in report["results"])
    digest = json.loads(
        Path(plan["metadataComplete"]).with_name("digests").joinpath("normal.json").read_bytes()
    )["actual"]
    assert report["corpusDigest"] == digest == expected["priorDigest"]
    ledger = [json.loads(line) for line in (actual / "actual-first.jsonl").read_text().splitlines()]
    assert [{key: row[key] for key in ["ruleId", "caseId"]} for row in ledger] == expected[
        "membership"
    ]
    stages = [
        json.loads(line)
        for line in (actual / "capture-stages-first.jsonl").read_text().splitlines()
    ]
    by_case = {}
    for row in stages:
        by_case.setdefault(row["ordinal"], []).append(row)
        assert Path(row["opaqueFile"]).is_file()
    members = []
    for i, comparison in enumerate(ledger):
        rows = by_case[i]
        assert any(row["stage"] == "native-return-event" for row in rows)
        entry = [row for row in rows if row["stage"] == "comparison-entry"]
        assert len(entry) == 1
        raw = Path(entry[0]["jsonFile"]).read_bytes()
        assert raw == (json.dumps(comparison["actual"], allow_nan=False) + "\n").encode()
        folder = Path(entry[0]["jsonFile"]).parent
        result = json.loads((folder / "comparison-return.json").read_bytes())
        assert result == {"returnedDifferences": [], "priorRunnerErrors": []}
        assert json.loads((folder / "prior-runner-errors.json").read_bytes()) == []
        members.append(
            {
                "ordinal": i,
                "ruleId": comparison["ruleId"],
                "caseId": comparison["caseId"],
                "rawSha256": hashlib.sha256(raw).hexdigest(),
            }
        )
    terminal = json.loads(
        Path(
            "/tmp/oba-current-root-authenticated-consumer-normal-outer-first-20261218/terminal.json"
        ).read_bytes()
    )
    assert terminal == {
        "exit": 1,
        "fiveTreesUnchanged": True,
        "inventoryErrors": [],
        "inputDrift": [],
    }
    receipt = {
        "scope": "SAVED_ONLY_POSTCHECK_COMPLETION_NOT_ORIGINAL_TERMINAL_REPAIR",
        "cases": 3405,
        "rules": 97,
        "reportSha256": hashlib.sha256((actual / "report.json").read_bytes()).hexdigest(),
        "digest": digest,
        "schemaPass": True,
        "all3405SavedComparisonsEmpty": True,
        "opaquePickleLoaded": False,
        "sdkImports": 0,
        "originalNormalTerminal": 1,
        "originalNamespaceSearchLocations": "NOT_OBSERVED_REMAINS_MISSING",
        "newScientificCalls": 0,
    }
    (out / "membermap.json").write_text(json.dumps(members, indent=2) + "\n")
    (out / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
