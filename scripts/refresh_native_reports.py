"""Refresh independent native rule evidence, retaining successes when another rule blocks.

Each result is produced by the existing native runner through the scoped-input
wrapper. Process errors stay in the campaign journal; no numerical rows are
invented for a runner that did not produce a report.
"""

import argparse
import fnmatch
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from conformance.build_matrix import load_reports  # noqa: E402
from conformance.incremental import atomic_write  # noqa: E402
from conformance.provenance import corpus_digest  # noqa: E402


def native_command(language, engine):
    if language == "python":
        return [
            "python",
            "-m",
            "open_building_analytics.conformance",
            "--rules",
            "{rule}",
            "--out",
            "{out}",
        ]
    if language == "rust":
        return [
            "cargo",
            "run",
            "-p",
            "oba-cli",
            "--",
            "conformance",
            "--rules",
            "{rule}",
            "--out",
            "{out}",
        ]
    return [
        "python",
        "packages/sql/harness/run.py",
        "--engine",
        engine,
        "--rules",
        "{rule}",
        "--out",
        "{out}",
    ]


def rules(language, engine):
    selected = []
    for path in sorted((ROOT / "rules").rglob("card.yaml")):
        card = json.loads(path.read_bytes())
        if card["implementations"][language]["status"] == "not_implemented":
            continue
        # These two declared source ABIs have no DuckDB contract.
        if (
            language == "sql"
            and engine == "duckdb"
            and any(
                card["pipeline"].get(key, {}).get("id") == profile
                for key, profile in (
                    ("profile", "openfdd-postgres-16b34032-v1"),
                    ("sourceScreening", "openfdd-ahu-screening-postgres-16b34032-v1"),
                )
            )
        ):
            continue
        selected.append(card["id"])
    return selected


def merge(paths, language, out):
    reports = [json.loads(path.read_bytes()) for path in paths]
    if not reports:
        return 0
    if any(r["language"] != language or "evaluationProfile" in r for r in reports):
        raise ValueError("Cannot combine different report namespaces")
    contexts = {r["cacheContext"] for r in reports}
    engines = {r.get("engine") for r in reports}
    if len(contexts) != 1 or len(engines) != 1:
        raise ValueError("Cannot combine different native execution contexts")
    results = [row for report in reports for row in report["results"]]
    keys = [(r["ruleId"], r["caseId"]) for r in results]
    if len(keys) != len(set(keys)):
        raise ValueError("Cannot combine duplicate native case evidence")
    value: dict[str, Any] = dict(
        language=language,
        corpusDigest=corpus_digest(ROOT, language),
        cacheContext=next(iter(contexts)),
        results=results,
        ruleDigests={rule: digest for r in reports for rule, digest in r["ruleDigests"].items()},
    )
    engine = next(iter(engines))
    if engine:
        value["engine"] = engine
    candidate = paths[0].parent / ".merge-candidate.json"
    atomic_write(candidate, value)
    validated = load_reports([candidate], ROOT)[0]
    current = {rule for rule, stale in validated["_staleRules"].items() if not stale}
    if not current:
        return 0
    value["results"] = [row for row in results if row["ruleId"] in current]
    value["ruleDigests"] = {
        rule: digest for rule, digest in value["ruleDigests"].items() if rule in current
    }
    atomic_write(out, value)
    return len(current)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--language", choices=("python", "rust", "sql"), required=True)
    parser.add_argument("--engine", choices=("duckdb", "postgres"), default="duckdb")
    parser.add_argument("--rules", default="*", help="Replay matching rules; retain current peers")
    parser.add_argument("--campaign", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.campaign.mkdir(parents=True, exist_ok=True)
    inventory = rules(args.language, args.engine)
    selected = [rule for rule in inventory if fnmatch.fnmatchcase(rule, args.rules)]
    if not selected:
        parser.error("Selector matches no supported native rules")
    summary: dict[str, Any] = dict(
        language=args.language,
        engine=args.engine if args.language == "sql" else None,
        rules=[],
        complete=False,
    )
    raw = args.campaign / "raw"
    raw.mkdir(exist_ok=True)
    for position, rule in enumerate(selected, 1):
        out = args.campaign / (rule + ".json")
        command = [
            sys.executable,
            "-m",
            "conformance.incremental",
            "--language",
            args.language,
            "--rules",
            rule,
            "--out",
            str(out),
            "--work-dir",
            tempfile.mkdtemp(prefix=rule + "-", dir=raw),
            "--",
            *native_command(args.language, args.engine),
        ]
        with (args.campaign / (rule + ".log")).open("a") as log:
            result = subprocess.run(command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
        record = dict(ruleId=rule, exitCode=result.returncode, report=out.is_file())
        if out.is_file():
            rows = json.loads(out.read_bytes())["results"]
            record.update(cases=len(rows), passed=sum(r["pass"] for r in rows))
        summary["rules"].append(record)
        atomic_write(args.campaign / "summary.json", summary)
        print(
            f"{args.language}/{args.engine if args.language == 'sql' else 'native'} "
            f"{position}/{len(selected)} {rule}: "
            f"{record.get('passed', 0)}/{record.get('cases', 0)} cases; exit {result.returncode}",
            flush=True,
        )
    paths = [args.campaign / (rule + ".json") for rule in inventory]
    summary["currentRuleReports"] = merge(
        [path for path in paths if path.is_file()], args.language, args.out
    )
    summary["complete"] = True
    atomic_write(args.campaign / "summary.json", summary)
    return int(any(r["exitCode"] for r in summary["rules"]))


if __name__ == "__main__":
    raise SystemExit(main())
