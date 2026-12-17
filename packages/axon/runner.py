"""Canonical capability-aware report adapter for the handwritten compiled Haxall library."""

import argparse
from collections import Counter
import fnmatch
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

from packages.axon.harness.library_guard import verify_library
from packages.axon.harness.run import ARTIFACTS, ROOT, RULES, run
from packages.axon.harness.source_api import source_rule_ids
from packages.axon.harness.source_conformance import run_source
from packages.axon.harness.apar_api import IDS as APAR_IDS
from packages.axon.harness.apar_api import selected_card as apar_card, verify_card_witness

PACKAGE = ROOT / "packages/axon"
EXECUTING_DRIVER = Path(__file__).resolve()


def catalog_cards(repository):
    cards = [
        json.loads(path.read_text()) for path in sorted((repository / "rules").rglob("card.yaml"))
    ]
    if len({card["id"] for card in cards}) != len(cards):
        raise ValueError("Duplicate catalog card id")
    return cards


def describe(repository, rule_id):
    for card in catalog_cards(repository):
        if card["id"] == rule_id:
            return card
    raise KeyError("Unknown rule: " + rule_id)


def collect(repository, pattern):
    matched, claimed = [], []
    seen = set()
    apar_witness_checked = False
    for path in sorted((repository / "rules").rglob("card.yaml")):
        card = json.loads(path.read_text())
        if not fnmatch.fnmatchcase(card["id"], pattern):
            continue
        if card["id"] in seen:
            raise ValueError("Duplicate selected card id: " + card["id"])
        seen.add(card["id"])
        matched.append(card["id"])
        if card["implementations"]["axon"]["status"] != "not_implemented":
            if (
                card["id"] in APAR_IDS
                or (type(card["id"]) is str and card["id"].startswith("apar."))
                or card.get("family") == "apar"
                or (isinstance(card.get("pipeline"), dict) and "apar" in card["pipeline"])
            ):
                apar_card(repository, card["id"])
                if (
                    path
                    != repository / "rules/apar" / card["id"].removeprefix("apar.") / "card.yaml"
                ):
                    raise ValueError("APAR card is outside its exact canonical path")
                if not apar_witness_checked:
                    verify_library(PACKAGE, repository)
                    verify_card_witness(repository)
                    apar_witness_checked = True
            cases = [
                json.loads(p.read_text())["id"]
                for p in sorted(path.parent.glob("vectors/*/case.json"))
            ]
            if len(cases) != len(set(cases)):
                raise ValueError("Duplicate case ids for selected capability: " + card["id"])
            claimed.append((card["id"], cases))
    if not matched:
        raise ValueError("not_implemented: selector matches no catalog card")
    return claimed


def corpus_digest(repository):
    path = repository / "conformance/provenance.py"
    if path.read_bytes() != (ROOT / "conformance/provenance.py").read_bytes():
        raise ValueError("Selected provenance helper differs from executing source")
    spec = importlib.util.spec_from_file_location("axon_provenance", path)
    if spec is None or spec.loader is None:
        raise ValueError("Selected provenance helper unavailable")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.corpus_digest(repository, "axon")


def failure(rule, case):
    return {
        "ruleId": rule,
        "caseId": case,
        "level": 2,
        "pass": False,
        "differences": [
            "not_implemented: no handwritten native Axon entrypoint for claimed capability"
        ],
        "implementationVersion": "0.1.0",
        "runtimeVersion": "Haxall4.0.7/Fantom1.0.84.4007",
    }


def conformance(repository, pattern, out):
    out.unlink(missing_ok=True)
    if EXECUTING_DRIVER.read_bytes() != (PACKAGE / "runner.py").read_bytes():
        raise ValueError("Executing Axon report driver differs from selected runtime source")
    claims = collect(repository, pattern)
    verify_library(PACKAGE, repository)
    before = corpus_digest(repository)
    known = {rule for rule, _ in claims if rule in RULES}
    rows = []
    if known:
        candidate = ARTIFACTS / "results.json"
        run(pattern, candidate, repository, library=True, selected_rules=known)
        rows = json.loads(candidate.read_text())["results"]
    available_source = source_rule_ids()
    source = {rule for rule, _ in claims if rule in available_source}
    if source:
        rows.extend(run_source(repository, source, pattern))
    apar = {rule for rule, _ in claims if rule in APAR_IDS}
    if apar:
        from packages.axon.harness.apar_normal import run_apar

        rows.extend(run_apar(repository, apar, pattern))
    for rule, cases in claims:
        if rule not in RULES and rule not in available_source and rule not in APAR_IDS:
            rows.extend(failure(rule, case) for case in cases or ["missing-vectors"])
    expected = Counter(
        (rule, case) for rule, cases in claims for case in cases or ["missing-vectors"]
    )
    actual = Counter((row["ruleId"], row["caseId"]) for row in rows)
    if (
        any(count != 1 for count in expected.values())
        or any(count != 1 for count in actual.values())
        or actual != expected
    ):
        raise ValueError("Native Axon report is incomplete or duplicates selected capability cases")
    verify_library(PACKAGE, repository)
    if corpus_digest(repository) != before:
        raise ValueError("Source/spec/card/vector corpus changed during Axon execution")
    report = {
        "language": "axon",
        "engine": "Haxall4.0.7/compiled-Xeto",
        "corpusDigest": before,
        "results": rows,
    }
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    passed = sum(row["pass"] for row in rows)
    print(f"Canonical Axon: {passed}/{len(rows)} claimed cases passed")
    return int(any(not row["pass"] for row in rows))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--rules", default="*")
    parser.add_argument("--out", type=Path)
    metadata = parser.add_mutually_exclusive_group()
    metadata.add_argument("--list", action="store_true")
    metadata.add_argument("--describe", metavar="RULE_ID")
    args = parser.parse_args()
    try:
        if args.list or args.describe:
            print(
                json.dumps(
                    catalog_cards(args.root) if args.list else describe(args.root, args.describe),
                    indent=2,
                )
            )
            return 0
        if args.out is None:
            parser.error("--out is required for conformance")
        return conformance(args.root.resolve(), args.rules, args.out)
    except (OSError, ValueError, KeyError, RuntimeError, subprocess.SubprocessError) as error:
        if args.out is not None:
            args.out.unlink(missing_ok=True)
        print(
            json.dumps({"error": {"code": "invalid_runtime_or_inputs", "message": str(error)}}),
            file=sys.stderr,
        )
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
