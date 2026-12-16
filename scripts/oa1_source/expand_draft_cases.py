"""Bind every deterministic hand source case per equipment; copy source decimals only."""

import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from scripts.oa1_source.draft_corpus import (  # noqa: E402
    HAND,
    OUT,
    PROFILE,
    TEMPERATURES,
    OPTIONAL,
    write,
    sha,
)


def bind(source, equipment):
    """Explicit synthetic adapter; no scientific values or units are inferred."""
    rows = [r for r in source["rows"] if r["equipment_id"] == equipment]
    template = json.loads((OUT / "initial-seven/healthy/request.json").read_bytes())
    template["binding"]["equipmentId"] = equipment
    template["parameterization"] = {
        "adapter": "source-tuner-v1",
        "pollSeconds": source["pollSeconds"],
        "overrides": source["params"],
    }
    template["timestampUtc"] = [row["timestamp_utc"] for row in rows]
    template["columns"] = {r: [row[r] for row in rows] for r in TEMPERATURES + OPTIONAL}
    return template


def main():
    index = json.loads((OUT / "corpus-index.json").read_bytes())
    records = []
    for case in index["sourceCases"]:
        source_id = case["sourceCaseId"]
        source_path = HAND / source_id / "request.json"
        source = json.loads(source_path.read_bytes())
        oracle_path = OUT / "source-decimal-oracles" / source_id / "decimal-expected.json"
        rows = json.loads(oracle_path.read_bytes())["rows"]
        equipment_ids = list(dict.fromkeys(row["equipment_id"] for row in source["rows"]))
        if not equipment_ids:
            equipment_ids = ["OA-HAND"]  # Explicit synthetic binding for empty group.
        assert len(rows) == len(equipment_ids) or not source["rows"]
        for equipment in equipment_ids:
            request = bind(source, equipment)
            aggregate = next((r for r in rows if r["equipment_id"] == equipment), None)
            case_id = source_id + ("--" + equipment if len(equipment_ids) > 1 else "")
            expected = {"profileId": PROFILE, "equipmentId": equipment, "aggregate": aggregate}
            folder = OUT / "all-bound" / case_id
            assert not folder.exists()
            write(folder / "request.json", request)
            write(folder / "expected.json", expected)
            ignored = (
                sorted(
                    set().union(*(set(r) for r in source["rows"]))
                    - {"equipment_id", "timestamp_utc", *TEMPERATURES, *OPTIONAL}
                )
                if source["rows"]
                else []
            )
            records.append(
                {
                    "id": case_id,
                    "sourceCaseId": source_id,
                    "equipmentId": equipment,
                    "kind": case["kind"],
                    "sourceHandRequestSha256": sha(source_path.read_bytes()),
                    "oracleSha256": sha(oracle_path.read_bytes()),
                    "sourceRows": len(source["rows"]),
                    "boundRows": len(request["timestampUtc"]),
                    "unmappedUnusedSourceColumns": ignored,
                    "groupSplit": len(equipment_ids) > 1,
                }
            )
    assert len(records) == 75
    write(
        OUT / "all-bound-index.json",
        {
            "scope": "DRAFT75 explicit singular bindings from74 source cases; no evaluator",
            "cases": records,
        },
    )
    split = [r for r in records if r["groupSplit"]]
    assert len(split) == 2 and sum(r["boundRows"] for r in split) == split[0]["sourceRows"]
    write(
        OUT / "equipment-split-proof.json",
        {
            "scope": "Structural partition, not candidate comparison",
            "sourceCaseId": "equipment-isolation",
            "partition": split,
            "disjointEquipmentIds": True,
            "allOriginalRowsAssignedExactlyOnce": True,
            "emptyGroupBoundExplicitly": "OA-HAND",
        },
    )


if __name__ == "__main__":
    main()
