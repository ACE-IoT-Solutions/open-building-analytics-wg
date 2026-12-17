"""Wrap unchanged source oracle fields with explicitly declared public binding metadata."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from draft_schemas import PROFILE, RULE, dump  # noqa: E402
from freeze_controls import PRIVATE, binding  # noqa: E402


def main():
    index = json.loads((PRIVATE.parent / "source-fixtures-index.json").read_bytes())
    hand = json.loads(
        (
            HERE.parents[2]
            / "docs/evidence/chw1-source-hand-authority-20261216/_generated/hand.json"
        ).read_bytes()
    )
    kinds = {case["id"]: case["kind"] for case in hand["cases"]}
    records = []
    skipped = []
    for case in index["records"]:
        name = case["id"]
        source_file = PRIVATE / name / "frozen-input-and-expectation.json"
        actual_file = PRIVATE / name / "actual-original-source.json"
        frozen = json.loads(source_file.read_bytes())
        observed = json.loads(actual_file.read_bytes())
        if name == "missing-required-history-column":
            assert observed["error"]["sqlState"] == "42703"
            skipped.append(
                {
                    "originalCaseId": name,
                    "reason": "Required public column refuses before fold; original source42703 retained as distinct private obligation",
                    "sourceRawSha256": hashlib.sha256(actual_file.read_bytes()).hexdigest(),
                    "publicControlId": "missing-public-column-not-source42703",
                }
            )
            continue
        source = frozen["request"]
        keys = sorted(
            {row["equipment_id"] for row in source["rows"]}, key=lambda key: (key is not None, key)
        )
        bindings = []
        for i, key in enumerate(keys):
            selected = binding()
            selected["sourceEquipmentId"] = key
            selected["hardwareRef"] = "synthetic-qualified-water-loop-" + str(i)
            selected["physicalQualification"]["analysisBoundaryRef"] = (
                "explicit-loop-boundary-" + str(i)
            )
            bindings.append(selected)
        if name == "empty-history-unused-bindings":
            unused = binding()
            unused["sourceEquipmentId"] = "unused-source-key"
            bindings.append(unused)
        request = {
            "profileId": PROFILE,
            "ruleId": RULE,
            "adapter": "source-history-v1",
            "units": "source-units-v1",
            "bindings": bindings,
            "parameterization": {
                "adapter": "source-tuner-v1",
                "pollSeconds": source["pollSeconds"],
                "overrides": source["sourceTunerOverrides"],
            },
            "rows": deepcopy(source["rows"]),
        }
        if observed["error"] is None:
            hardware = {item["sourceEquipmentId"]: item["hardwareRef"] for item in bindings}
            expected = {
                "profileId": PROFILE,
                "groups": [
                    {
                        "equipmentId": hardware[row["equipment_id"]],
                        "sourceEquipmentId": row["equipment_id"],
                        "aggregate": row,
                    }
                    for row in sorted(
                        observed["rows"],
                        key=lambda row: (row["equipment_id"] is not None, row["equipment_id"]),
                    )
                ],
            }
        else:
            assert observed["error"]["sqlState"] == "22003"
            expected = {
                "profileId": PROFILE,
                "ruleId": RULE,
                "error": {
                    "code": "source_execution_error",
                    "path": "",
                    "message": "Source float8 subtraction overflow.",
                    "sqlState": "22003",
                },
            }
        folder = HERE / "_generated/projected-source-corpus" / name
        dump(folder / "request.json", request)
        dump(folder / "expected.json", expected)
        records.append(
            {
                "caseId": name,
                "ruleId": RULE,
                "kind": kinds.get(name, "boundary"),
                "basis": "Unchanged original source aggregate/SQLSTATE; explicitly authored physical/outer/error-message projection",
                "originalSourceInputSha256": hashlib.sha256(source_file.read_bytes()).hexdigest(),
                "originalSourceActualSha256": hashlib.sha256(actual_file.read_bytes()).hexdigest(),
                "requestSha256": hashlib.sha256((folder / "request.json").read_bytes()).hexdigest(),
                "expectedSha256": hashlib.sha256(
                    (folder / "expected.json").read_bytes()
                ).hexdigest(),
            }
        )
    assert len(records) == 66 and len(skipped) == 1
    dump(
        HERE / "_generated/projected-source-index.json",
        {
            "status": "UNREGISTERED PRE-EXECUTION PROJECTION, NOT A QUALIFIED MANIFEST",
            "sourceObservationCount": 67,
            "projectedCount": 66,
            "sevenKinds": sorted({record["kind"] for record in records}),
            "kindBasis": "Original35 kinds exact; additive source/batch/time boundary probes explicitly boundary",
            "records": records,
            "excludedPrivateOnlyObligations": skipped,
        },
    )


if __name__ == "__main__":
    main()
