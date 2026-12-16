"""Merge validated vector results; missing, stale or partial evidence never verifies a cell."""

import argparse
import json
import sys
import subprocess
from pathlib import Path
from typing import Any

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from conformance.provenance import corpus_digest  # noqa: E402 - repository bootstrap for direct script invocation

LANGUAGES = ["python", "rust", "sql", "r", "axon", "cdl"]


def load_reports(paths, root=ROOT):
    schema = json.loads((root / "conformance/results.schema.json").read_text())
    reports = []
    for path in paths:
        report = json.loads(path.read_text())
        jsonschema.validate(report, schema)
        keys = [(r["ruleId"], r["caseId"]) for r in report["results"]]
        if len(keys) != len(set(keys)):
            raise ValueError(f"{path}: duplicate rule/case result")
        for result in report["results"]:
            if result["pass"] and result["differences"]:
                raise ValueError(f"{path}: passing result cannot contain differences")
        report["_stale"] = report["corpusDigest"] != corpus_digest(root, report["language"])
        report["_path"] = path.name
        reports.append(report)
    return reports


def build_matrix(reports, root=ROOT) -> dict[str, Any]:
    digest = corpus_digest(root)
    rows = []
    for path in sorted((root / "rules").rglob("card.yaml")):
        card = json.loads(path.read_text())
        required = set()
        for case_path in path.parent.glob("vectors/*/case.json"):
            if "resetTrim" in card["pipeline"]:
                from conformance.reset_trim import decode_case

                case = decode_case(case_path, card["id"], root=root)
                required.add(case["case_id"])
            else:
                case = json.loads(case_path.read_text())
                if case["basis"]["kind"] != "regression":
                    required.add(case["id"])
        cells = {}
        for language in LANGUAGES:
            implementation = card["implementations"][language]
            cell: dict[str, Any] = {
                "status": "not implemented",
                "reason": "No native implementation evidence.",
                "casesPassed": 0,
                "casesRequired": len(required),
                "reports": [],
            }
            if language == "cdl" and not implementation["expressible"]:
                cell.update(status="not expressible", reason=implementation["reason"])
                cells[language] = cell
                continue
            candidates = [r for r in reports if r["language"] == language]
            evidence = [
                r for r in candidates if any(row["ruleId"] == card["id"] for row in r["results"])
            ]
            if evidence:
                errors, counts = [], []
                for report in evidence:
                    cell["reports"].append(report["_path"])
                    if report["_stale"]:
                        errors.append(f"{report['_path']}: stale corpus digest")
                        continue
                    records = {
                        r["caseId"]: r for r in report["results"] if r["ruleId"] == card["id"]
                    }
                    missing = required - set(records)
                    known = (
                        required
                        if "resetTrim" in card["pipeline"]
                        else {p.parent.name for p in path.parent.glob("vectors/*/case.json")}
                    )
                    unexpected = set(records) - known
                    if missing:
                        errors.append(f"{report['_path']}: missing cases {sorted(missing)}")
                    if unexpected:
                        errors.append(f"{report['_path']}: unknown cases {sorted(unexpected)}")
                    passing = 0
                    for case_id in required & set(records):
                        result = records[case_id]
                        if not result["pass"] or result["level"] < 2:
                            errors.append(f"{report['_path']}: {case_id} failed or lacks Level 2")
                        else:
                            passing += 1
                    counts.append(passing)
                implementation_path = implementation["path"]
                if not implementation_path or not (root / implementation_path).is_file():
                    errors.append("Declared native implementation path is missing.")
                if not required:
                    errors.append("No non-regression vectors.")
                if language == "sql":
                    engines = {r.get("engine") for r in evidence}
                    source_profile = card.get("pipeline", {}).get("profile", {}).get("id")
                    required_engines = (
                        {"postgres"}
                        if source_profile == "openfdd-postgres-16b34032-v1"
                        or (
                            card.get("pipeline", {}).get("sourceScreening", {}).get("id")
                            == "openfdd-ahu-screening-postgres-16b34032-v1"
                            and card["id"]
                            in {
                                "openfdd." + slug
                                for slug in (
                                    "ahu-ducthi",
                                    "ahu-satdev",
                                    "ahu-simul",
                                    "cmd-1",
                                    "dmp-1",
                                    "vlv-1",
                                )
                            }
                        )
                        else {"duckdb", "postgres"}
                    )
                    if not required_engines.issubset(engines):
                        errors.append(
                            "Source SQL requires PostgreSQL evidence."
                            if len(required_engines) == 1
                            else "SQL requires both DuckDB and PostgreSQL evidence."
                        )
                cell.update(
                    status="failing" if errors else "verified",
                    reason="; ".join(errors)
                    if errors
                    else "Every independent vector passes Level 2.",
                    casesPassed=min(counts, default=0),
                )
            elif implementation["status"] != "not_implemented":
                cell.update(status="failing", reason="Native implementation has no result report.")
            cells[language] = cell
        rows.append(
            {
                "id": card["id"],
                "title": card["title"],
                "revision": card["revision"],
                "status": card["status"],
                "languages": cells,
            }
        )
    upstream_file = root / "spec/upstream/openfdd.lock.json"
    upstream = json.loads(upstream_file.read_text()) if upstream_file.exists() else {}
    commit = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=root, text=True, capture_output=True, check=False
    )
    worktree = subprocess.run(
        ["git", "status", "--porcelain"], cwd=root, text=True, capture_output=True, check=False
    )
    return {
        "buildCommit": commit.stdout.strip() if commit.returncode == 0 else None,
        "worktreeDirty": bool(worktree.stdout) if worktree.returncode == 0 else None,
        "upstream": {key: upstream.get(key) for key in ["repository", "commit", "release"]},
        "specVersion": (root / "spec/VERSION").read_text().strip(),
        "corpusDigest": digest,
        "implementationDigests": {lang: corpus_digest(root, lang) for lang in LANGUAGES},
        "languages": LANGUAGES,
        "rules": rows,
    }


def markdown(matrix):
    lines = [
        "# Conformance matrix",
        "",
        "A language cell verifies vector behavior, not source review or guideline compliance.",
        "",
        "| Rule | Review state | " + " | ".join(LANGUAGES) + " |",
        "|---|---|" + "---|" * len(LANGUAGES),
    ]
    for rule in matrix["rules"]:
        cells = [rule["languages"][lang]["status"] for lang in LANGUAGES]
        lines.append("| " + " | ".join([rule["id"], rule["status"]] + cells) + " |")
    lines.extend(
        ["", "Missing, stale, incomplete and failed reports cannot establish verification.", ""]
    )
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reports", nargs="*", type=Path)
    parser.add_argument("--out", type=Path, default=ROOT / "web/public/conformance.json")
    parser.add_argument("--markdown", type=Path, default=ROOT / "conformance/matrix.md")
    args = parser.parse_args()
    paths = args.reports or sorted((ROOT / "conformance/results").glob("*.json"))
    matrix = build_matrix(load_reports(paths))
    for path, text in [
        (args.out, json.dumps(matrix, indent=2) + "\n"),
        (args.markdown, markdown(matrix)),
    ]:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    print(f"Matrix: {len(matrix['rules'])} rules, {len(paths)} reports")
    failures = [
        f"{rule['id']}/{language}: {cell['reason']}"
        for rule in matrix["rules"]
        for language, cell in rule["languages"].items()
        if cell["status"] == "failing"
    ]
    for failure in failures:
        print(failure)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
