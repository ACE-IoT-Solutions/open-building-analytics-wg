"""Offline identity and first-output audit; executes no renderer or SQL."""

import argparse
import hashlib
import json
import re
from datetime import datetime
from pathlib import Path


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--packet", type=Path, required=True)
    parser.add_argument("--observations", type=Path, required=True)
    parser.add_argument("--blind-archive", type=Path, required=True)
    parser.add_argument("--isolated-source", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    repo = args.packet.resolve().parents[2]
    expanded = args.packet / "expanded-freeze"
    counts = {
        "originalPacketMembers": 0,
        "sourceWitnesses": 0,
        "inheritedPacketMembers": 0,
        "isolatedSourceFiles": 0,
        "expandedMetadata": 0,
        "inputAndAnswerPins": 0,
        "renderedQueries": 0,
        "unchangedCtePrefixes": 0,
        "equipmentIdentities": 0,
        "timestampSeries": 0,
    }
    intake = repo / "docs/evidence/openfdd-remaining-source-intake-20261215"
    for member in json.loads((intake / "manifest.json").read_text())["members"]:
        assert sha(intake / member["path"]) == member["sha256"], member["path"]
        counts["inheritedPacketMembers"] += 1
        if args.isolated_source and member["path"].startswith("upstream/"):
            assert (
                sha(args.isolated_source / member["path"].removeprefix("upstream/"))
                == member["sha256"]
            )
            counts["isolatedSourceFiles"] += 1
    for name, expected in json.loads((args.packet / "packet-manifest.json").read_text())[
        "sha256"
    ].items():
        assert sha(args.packet / name) == expected, name
        counts["originalPacketMembers"] += 1
    source_manifest = json.loads((args.packet / "source-manifest.json").read_text())
    for member in source_manifest["members"]:
        assert sha(repo / member["path"]) == member["sha256"], member["path"]
        counts["sourceWitnesses"] += 1
    for name, expected in json.loads((expanded / "manifest.json").read_text())[
        "membersSha256"
    ].items():
        assert sha(expanded / name) == expected, name
        counts["expandedMetadata"] += 1
    for manifest in sorted((expanded / "freeze-manifests").glob("*.json")):
        for member in json.loads(manifest.read_text())["members"]:
            for field in ("input", "answer"):
                assert sha(expanded / member[field]) == member[field + "Sha256"], member["id"]
                counts["inputAndAnswerPins"] += 1
    expected_blind = json.loads((expanded / "blind-archive-receipt.json").read_text())["sha256"]
    assert sha(args.blind_archive) == expected_blind
    for index in sorted((expanded / "index").glob("*.json")):
        metadata = json.loads((args.packet / "parameters" / index.name).read_text())
        template_member = next(
            member
            for member in source_manifest["members"]
            if member["path"].endswith("/" + metadata["tuning"]["sql_file"])
        )
        template = (repo / template_member["path"]).read_text()
        for member in json.loads(index.read_text())["members"]:
            if member["outcome"] != "success":
                assert not (args.observations / "cases" / member["id"]).exists()
                continue
            case = args.observations / "cases" / member["id"]
            request = json.loads((expanded / member["input"]).read_text())
            binding = json.loads((case / "binding.json").read_text())
            assert binding["inputSha256"] == sha(expanded / member["input"])
            assert binding["templateSha256"] == template_member["sha256"]
            assert binding["rendererSha256"] == next(
                m["sha256"]
                for m in source_manifest["members"]
                if m["path"].endswith("/sql/fdd/render_rule.py")
            )
            assert binding["renderedSha256"] == sha(case / "original-rendered.sql")
            rendered = re.sub(
                r"\{\{([A-Z_0-9]+)\}\}", lambda m: binding["literals"][m[1]], template
            )
            assert rendered.encode() == (case / "original-rendered.sql").read_bytes()
            counts["renderedQueries"] += 1
            prefix = rendered.rsplit("\nSELECT\n", 1)[0]
            assert (case / "trace-projection.sql").read_text().startswith(prefix + "\nSELECT ")
            counts["unchangedCtePrefixes"] += 1
            original = json.loads((case / "first-original.json").read_text())
            assert "exceptionClass" not in original
            equipment_index = original["columns"].index("equipment_id")
            assert original["rows"][0][equipment_index] == request["equipment"]["id"]
            counts["equipmentIdentities"] += 1
            trace = json.loads((case / "first-trace.json").read_text())
            assert "exceptionClass" not in trace
            actual_times = [datetime.fromisoformat(row[0]) for row in trace["rows"]]
            input_times = [datetime.fromisoformat(value) for value in request["timestampsUtc"]]
            assert actual_times == input_times, member["id"]
            counts["timestampSeries"] += 1
    refused = json.loads((args.observations / "adapter-refusals-not-executed.json").read_text())
    assert len(refused) == 130 and all(row["executedSql"] is False for row in refused)
    with args.output.open("x") as stream:
        json.dump(
            {
                "checks": counts,
                "adapterRefusalsNotExecuted": len(refused),
                "blindArchiveSha256": expected_blind,
                "differences": [],
            },
            stream,
            indent=2,
        )
        stream.write("\n")


if __name__ == "__main__":
    main()
