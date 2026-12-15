"""Read-only checks for the pinned17-row legacy C8 preparation and claims audit."""

import hashlib
import json
from pathlib import Path
import re
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "docs/evidence/legacy-c8-reconciliation"


def read(name: str) -> dict:
    return json.loads((EVIDENCE / name).read_text())


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    ledger = read("reconciliation.json")
    rows = ledger["rows"]
    assert len(rows) == 17
    actual = {
        str(path.relative_to(ROOT))
        for group in ("ahu", "vav", "waterside")
        for path in (
            ROOT / "packages/python/src/open_building_analytics/legacy/rules" / group
        ).glob("*.py")
        if path.name != "__init__.py"
    }
    assert {row["originalPath"] for row in rows} == actual
    assert len({row["legacyId"] for row in rows}) == 17
    table_rows = [
        line for line in (EVIDENCE / "review.md").read_text().splitlines() if line.startswith("| [")
    ]
    assert len(table_rows) == 17
    assert all(any(f"[{row['legacyId']}]" in line for line in table_rows) for row in rows)
    assert sum(row["decision"] == "superseded-by" for row in rows) == 3
    assert sum(row["decision"] == "keep-candidate" for row in rows) == 14
    for row in rows:
        assert sha((ROOT / row["originalPath"]).read_bytes()) == row["originalSha256"]
        assert row["retirementStatus"] == "blocked"
        assert row["independentMigrationGoldens"] == "pending"
        if row["decision"] == "keep-candidate":
            assert row["candidateBasis"] == "oba-original"
            assert row["proposedOriginalId"].startswith("oba.")
            assert not row["replacementCardIds"]
        else:
            assert row["replacementCardIds"] and row["proposedOriginalId"] is None
    for entry in read("legacy-source-custody.json")["files"]:
        assert sha((ROOT / entry["path"]).read_bytes()) == entry["sha256"], entry["path"]
    source_ids = {
        entry["id"] for entry in json.loads((ROOT / "spec/sources.json").read_text())["sources"]
    }
    witnesses = {entry["id"]: entry for entry in read("card-witnesses.json")["cards"]}
    archived = {entry["id"]: entry for entry in read("card-payload-archive.json")["cards"]}
    assert set(archived) == set(witnesses)
    for card in witnesses.values():
        archived_card = archived[card["id"]]
        assert archived_card["sha256"] == card["sha256"]
        assert archived_card["originalPath"] == card["path"]
        assert archived_card["originalCommit"] == card["commit"]
        payload = (EVIDENCE / archived_card["archivePath"]).read_bytes()
        if card["availability"] == "current-at-baseline":
            assert (ROOT / card["path"]).read_bytes() == payload, card["id"]
        else:
            assert card["availability"] == "unmerged-pending-reference"
        assert sha(payload) == card["sha256"], card["id"]
        assert json.loads(payload)["id"] == card["id"]
        assert all(source["id"] in source_ids for source in card["sources"])
    for row in rows:
        for card_id in row["replacementCardIds"]:
            card = witnesses[card_id]
            assert card["availability"] == "current-at-baseline" and card["status"] == "reviewed"
            vector_dir = (ROOT / card["path"]).parent / "vectors"
            kinds = {
                json.loads(path.read_text())["kind"] for path in vector_dir.glob("*/case.json")
            }
            assert {
                "healthy",
                "fault",
                "boundary",
                "missing",
                "gate_off",
                "gap",
                "irregular",
            } <= kinds, card_id
        for card_id in row["pendingSource6CardIds"]:
            assert witnesses[card_id]["availability"] == "unmerged-pending-reference"
    originals = read("original-documents.json")["documents"]
    with ZipFile(EVIDENCE / "legacy-docs-before.zip") as archive:
        assert set(archive.namelist()) == {entry["path"] for entry in originals}
        for entry in originals:
            assert sha(archive.read(entry["path"])) == entry["sha256"]
    claims = read("claims-audit.json")
    for entry in claims["editedDocuments"]:
        assert sha((ROOT / entry["path"]).read_bytes()) == entry["afterSha256"]
    allowed = {
        (entry["path"], entry["line"], entry["lineSha256"])
        for entry in claims["retainedFunctionalPercentages"]
    }
    observed = set()
    for path in [ROOT / "README.md", *sorted((ROOT / "docs/legacy").glob("*.md"))]:
        for index, line in enumerate(path.read_text().splitlines(), 1):
            assert not re.search(r"\$\d|production[- ]ready", line, re.IGNORECASE), str(path)
            if re.search(r"\d\s?%", line):
                observed.add((str(path.relative_to(ROOT)), index, sha(line.encode())))
    assert observed == allowed
    print(
        json.dumps(
            {
                "legacyRows": 17,
                "sourceConceptSupersessions": 3,
                "originalCandidates": 14,
                "retirementsAuthorized": 0,
                "legacySourcePins": len(read("legacy-source-custody.json")["files"]),
                "cardWitnessPins": len(witnesses),
                "originalDocuments": len(originals),
                "retainedFunctionalPercentageLines": len(allowed),
                "status": "pass",
            }
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
