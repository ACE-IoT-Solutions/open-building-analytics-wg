"""Project pinned source decimals and seven literal hand inputs into a DRAFT corpus.

No evaluator, source query, tuner calculation or expected arithmetic runs here.
"""

import csv
import hashlib
import io
import json
import re
from pathlib import Path
import tarfile

ROOT = Path(__file__).resolve().parents[2]
HAND = ROOT / "docs/evidence/oa1-hand-authority-20261216/_generated"
ORIGINAL = ROOT / "docs/evidence/oa1-postgresql-oracle-20261216/_generated"
OUT = ROOT / "docs/evidence/oa1-canonical-contract-draft-20261216/_generated"
PROFILE = "openfdd-minimum-oa-postgres-16b34032-v1"
TEMPERATURES = ["mixed_air_temperature", "return_air_temperature", "outdoor_air_intake_temperature"]
OPTIONAL = [
    "outdoor_air_intake_minimum",
    "supply_fan_operating_status",
    "supply_fan_command",
    "operating_status",
]
SELECTION = {
    "healthy": "healthy-fraction20",
    "fault": "fault-default",
    "boundary": "fraction-equality15",
    "missing": "missing-mat",
    "gate_off": "proof-off",
    "gap": "gap-breaks-confirmation",
    "irregular": "irregular-early-long-hold",
}


def sha(body):
    return hashlib.sha256(body).hexdigest()


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n")


def project_row(row):
    """Original COPY explicitly uses NULL '\\N'; identity is literal text."""
    result = {"equipment_id": row["equipment_id"]}
    for key in ("fault_hours", "covered_hours", "active_hours", "fault_pct"):
        value = row[key]
        if value == "\\N":
            result[key] = None
        elif re.fullmatch(r"-?[0-9]+(?:\.[0-9]+)?", value):
            result[key] = value
        else:
            raise ValueError("Unexpected original NUMERIC CSV token")
    return result


def main():
    manifest = {p["path"]: p for p in json.loads((ORIGINAL / "archive-manifest.json").read_bytes())}
    hand_index = json.loads((HAND / "index.json").read_bytes())["cases"]
    records = []
    with tarfile.open(ORIGINAL / "first-probe.tar.gz", "r:gz") as archive:
        for case in hand_index:
            original_expected = json.loads((HAND / case["id"] / "expected.json").read_bytes())
            if "rows" not in original_expected:
                continue
            member = "first-probe/" + case["id"] + "/stdout.csv"
            file = archive.extractfile(member)
            assert file is not None
            raw = file.read()
            assert sha(raw) == manifest[member]["sha256"]
            rows = list(csv.DictReader(io.StringIO(raw.decode())))
            decimal_rows = [project_row(row) for row in rows]
            folder = OUT / "source-decimal-oracles" / case["id"]
            folder.mkdir(parents=True, exist_ok=False)
            (folder / "original.csv").write_bytes(raw)
            write(
                folder / "decimal-expected.json",
                {"columns": original_expected["columns"], "rows": decimal_rows},
            )
            records.append(
                {
                    "sourceCaseId": case["id"],
                    "kind": case["kind"],
                    "archiveMember": member,
                    "originalCsvSha256": sha(raw),
                    "originalHandPins": case["files"],
                    "expectedDecimalSha256": sha((folder / "decimal-expected.json").read_bytes()),
                }
            )
    assert len(records) == 74
    for kind, source_id in SELECTION.items():
        source = json.loads((HAND / source_id / "request.json").read_bytes())
        identities = {row["equipment_id"] for row in source["rows"]}
        assert len(identities) == 1 and not source["omittedColumns"]
        equipment = identities.pop()
        roles = {
            r: {
                "column": r,
                "sourceUnit": "DEG_C"
                if r in TEMPERATURES
                else "PERCENT"
                if r == OPTIONAL[0]
                else "boolean",
            }
            for r in TEMPERATURES + OPTIONAL
        }
        request = {
            "profileId": PROFILE,
            "ruleId": "openfdd.oa-1",
            "binding": {
                "equipmentId": equipment,
                "roles": roles,
                "physicalQualification": {
                    "fixtureOrSite": "synthetic-hand-fixture",
                    "mixingBoxId": "OA-HAND-box",
                    "mixingTopologyEvidence": "Frozen hand source review: hypothetical own mixing box; not a site qualification.",
                    "temperatureStationEvidence": "Frozen hand source review: MAT/RAT/own intake OAT in DEG_C, no SAT/weather substitution.",
                    "supplyFanEvidence": "Explicit hand columns: own supply fan status/command, no inferred running.",
                    "resolvedProofProvenance": "Explicit synthetic operating_status; no model traversal or inferred proof.",
                },
            },
            "parameterization": {
                "adapter": "source-tuner-v1",
                "pollSeconds": source["pollSeconds"],
                "overrides": source["params"],
            },
            "timestampUtc": [row["timestamp_utc"] for row in source["rows"]],
            "columns": {r: [row[r] for row in source["rows"]] for r in roles},
        }
        oracle = json.loads(
            (OUT / "source-decimal-oracles" / source_id / "decimal-expected.json").read_bytes()
        )
        assert len(oracle["rows"]) == 1
        expected = {"profileId": PROFILE, "equipmentId": equipment, "aggregate": oracle["rows"][0]}
        folder = OUT / "initial-seven" / kind
        write(folder / "request.json", request)
        write(folder / "expected.json", expected)
        write(
            folder / "provenance.json",
            {
                "sourceCaseId": source_id,
                "kind": kind,
                "derivation": "Structural binding/envelope projection only; decimal fields copied from original PG first output, no arithmetic.",
                "originalHandRequestSha256": sha((HAND / source_id / "request.json").read_bytes()),
                "sourceOracle": "source-decimal-oracles/" + source_id,
            },
        )
    write(
        OUT / "corpus-index.json",
        {
            "status": "DRAFT NOT ADMITTED; no evaluator",
            "sourceCases": records,
            "initialSeven": SELECTION,
            "originalSourceArchiveSha256": sha((ORIGINAL / "first-probe.tar.gz").read_bytes()),
            "decimalDerivation": "Pinned original raw PostgreSQL text/null, not prior tolerance-matched float expectations.",
        },
    )


if __name__ == "__main__":
    main()
