"""Read-only metadata/hash inventory; never imports or executes an evaluator."""

from collections import Counter
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent / "_generated"


def pin(path: Path) -> dict:
    body = path.read_bytes()
    return {
        "path": path.relative_to(ROOT).as_posix(),
        "bytes": len(body),
        "sha256": hashlib.sha256(body).hexdigest(),
    }


def write(name: str, value) -> None:
    target = OUT / name
    with target.open("x") as stream:
        json.dump(value, stream, indent=2)
        stream.write("\n")


def main() -> None:
    OUT.mkdir()
    identities, cases, authority = set(), [], set()
    cards, kinds = [], Counter()
    for card_path in sorted((ROOT / "rules/apar").glob("*/card.yaml")):
        card = json.loads(card_path.read_text())
        assert card["implementations"]["axon"]["status"] == "not_implemented"
        assert card["implementations"]["axon"]["path"] is None
        number = card["pipeline"]["apar"]["ruleNumber"]
        assert type(number) is int and card["id"] == f"apar.r{number:02}"
        own, own_kinds = [], Counter()
        authority.add(card_path)
        for case_path in sorted(card_path.parent.glob("vectors/*/case.json")):
            case = json.loads(case_path.read_text())
            expected_path = case_path.with_name("expected.json")
            input_path = case_path.with_name("input.csv")
            expected = json.loads(expected_path.read_text())
            assert set(expected) == {"raw", "confirmed", "summary"}
            identity = (card["id"], case["id"])
            assert identity not in identities
            identities.add(identity)
            with input_path.open(newline="") as stream:
                records = list(csv.reader(stream, strict=True))
            own_kinds[case["kind"]] += 1
            kinds[case["kind"]] += 1
            own.append(case["id"])
            cases.append(
                {
                    "ruleId": card["id"],
                    "caseId": case["id"],
                    "kind": case["kind"],
                    "dataRows": len(records) - 1,
                    "expectedScope": "raw/confirmed/summary only",
                    "files": [pin(p) for p in (case_path, input_path, expected_path)],
                }
            )
            authority.update((case_path, input_path, expected_path))
        assert set(own_kinds) == {
            "healthy",
            "fault",
            "boundary",
            "missing",
            "gate_off",
            "gap",
            "irregular",
        }
        cards.append(
            {
                "ruleId": card["id"],
                "caseCount": len(own),
                "kinds": dict(own_kinds),
                "caseIds": own,
                "pipeline": card["pipeline"]["apar"],
                "card": pin(card_path),
            }
        )
    assert len(cards) == 28 and len(cases) == 351
    roots = [
        "docs/evidence/apar-intake",
        "docs/evidence/apar-s5-supplement",
        "docs/evidence/apar-rust-candidate/boolean-controls",
        "docs/evidence/apar-rust-candidate/clock-controls",
        "docs/evidence/apar-python-candidate/boolean-controls",
        "docs/evidence/apar-python-clock-overlay/hand-controls",
        "docs/evidence/apar-native-admission/ingress-correction",
        "docs/evidence/apar-native-admission/python-clock-domain-overlay/controls",
        "docs/evidence/apar-native-admission/python-csv-width-overlay",
        "docs/evidence/apar-native-admission/python-pointer-overlay",
    ]
    controls = []
    for relative in roots:
        for path in sorted((ROOT / relative).rglob("*")):
            if not path.is_file():
                continue
            authority.add(path)
            if path.suffix != ".json":
                continue
            value = json.loads(path.read_text())
            groups = (
                {key: len(item) for key, item in value.items() if isinstance(item, list)}
                if isinstance(value, dict)
                else {"topLevelList": len(value)}
                if isinstance(value, list)
                else {}
            )
            controls.append({**pin(path), "listCountsNotDisjointCoverage": groups})
    references = [
        "spec/apar/README.md",
        "spec/apar/registry.json",
        "spec/apar-binding.schema.json",
        "docs/evidence/apar-r-native-20261216/_generated/python-frozen351.json",
        "docs/evidence/apar-r-native-20261216/_generated/rust-frozen351.json",
        "docs/evidence/apar-r-native-20261216/approved-plan.md",
        "packages/python/src/open_building_analytics/apar/engine.py",
        "packages/python/src/open_building_analytics/apar/binding.py",
        "packages/python/src/open_building_analytics/apar/context.py",
        "packages/python/src/open_building_analytics/apar/csv_ingress.py",
    ]
    authority.update(ROOT / name for name in references)
    for directory in [ROOT / "packages/axon", ROOT / "packages/rust/crates/oba-rules/src/apar"]:
        for path in directory.rglob("*"):
            if path.is_file() and not set(path.relative_to(directory).parts) & {
                "build",
                "lib",
                "__pycache__",
            }:
                authority.add(path)
    rows = [pin(path) for path in sorted(authority)]
    # Each generated hash shard remains below500 lines without a global exemption.
    shards = []
    for offset in range(0, len(rows), 350):
        name = f"files-{offset // 350:02}.json"
        body = (
            "[\n"
            + ",\n".join(
                json.dumps(row, separators=(",", ":")) for row in rows[offset : offset + 350]
            )
            + "\n]\n"
        )
        (OUT / name).write_text(body)
        shards.append(pin(OUT / name))
    with (OUT / "cases351.json").open("x") as stream:
        stream.write(
            "[\n" + ",\n".join(json.dumps(row, separators=(",", ":")) for row in cases) + "\n]\n"
        )
    with (OUT / "cards28.json").open("x") as stream:
        stream.write(
            "[\n" + ",\n".join(json.dumps(row, separators=(",", ":")) for row in cards) + "\n]\n"
        )
    with (OUT / "control-source-counts.json").open("x") as stream:
        stream.write(
            "[\n" + ",\n".join(json.dumps(row, separators=(",", ":")) for row in controls) + "\n]\n"
        )
    write(
        "inventory.json",
        {
            "scope": "Read-only current source/hand metadata, no candidate/evaluator/runtime",
            "base": "c0f38430114d80ad85eb88279a04b824b60a981a",
            "cards": 28,
            "axonNIM": 28,
            "literalCases": 351,
            "kindCounts": dict(kinds),
            "all7KindsPerCard": True,
            "authorityFiles": len(rows),
            "shards": shards,
            "fullCaptureReferencesAreRegressionOnly": [
                pin(ROOT / references[3]),
                pin(ROOT / references[4]),
            ],
        },
    )


if __name__ == "__main__":
    main()
