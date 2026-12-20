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
BLOCKING_STATUSES = {"failing", "stale", "unverified"}


def load_reports(paths, root=ROOT):
    schema = json.loads((root / "conformance/results.schema.json").read_text())
    reports = []
    for path in paths:
        report = json.loads(path.read_text())
        if "evaluationProfile" in report or report.get("schemaVersion") == "oba-profile-report-v1":
            raise ValueError("Profile report cannot enter the global report namespace")
        if any(
            r.get("ruleId") == "openfdd.oa-1"
            or r.get("caseId", "").startswith("oa1:")
            or (
                r.get("ruleId", "").startswith("g36.szvav.")
                and r.get("caseId", "").startswith("native:")
            )
            for r in report.get("results", [])
        ):
            raise ValueError("Native profile rows cannot enter global reports")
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


def build_matrix(reports, root=ROOT, profile_reports=()) -> dict[str, Any]:
    # Disjoint namespaces even for direct callers that bypass loaders.
    reports = [
        r
        for r in reports
        if "evaluationProfile" not in r
        and r.get("schemaVersion") != "oba-profile-report-v1"
        and not any(
            row.get("ruleId") == "openfdd.oa-1" or row.get("caseId", "").startswith("oa1:")
            for row in r.get("results", [])
        )
    ]
    digest = corpus_digest(root)
    rows = []
    for path in sorted((root / "rules").rglob("card.yaml")):
        card = json.loads(path.read_text())
        required = set()
        if "scheduleRuntime" in card["pipeline"]:
            from conformance.schedule_runtime import decode_case

            required.update(
                decode_case(case_path, card["id"], root=root)["id"]
                for case_path in path.parent.glob("vectors/*/request.json")
            )
        for case_path in path.parent.glob("vectors/*/case.json"):
            if "resetTrim" in card["pipeline"]:
                from conformance.reset_trim import decode_case

                case = decode_case(case_path, card["id"], root=root)
                required.add(case["case_id"])
            else:
                case = json.loads(case_path.read_text())
                if case["basis"]["kind"] != "regression":
                    required.add(case["id"])
        if card["id"] in {f"g36.fcu.fc{i:02d}" for i in range(1, 6)}:
            from conformance.unitary_fcu import native_cases

            from conformance.unitary_fcu_scoped import cases as scoped_cases

            required = {case["id"] for case in native_cases(root, card["id"])}
            required.update(case["id"] for case in scoped_cases(root, card["id"]))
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
            if implementation.get("profiles"):
                cell["reason"] = "Global contract has no native conformance evidence."
            if language == "cdl" and not implementation["expressible"]:
                cell.update(
                    status="not applicable",
                    reason=implementation["reason"],
                    casesRequired=0,
                )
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
                        if any(key in card["pipeline"] for key in ("resetTrim", "scheduleRuntime"))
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
                stale_only = bool(errors) and len(errors) == sum(r["_stale"] for r in evidence)
                cell.update(
                    status="stale" if stale_only else "failing" if errors else "verified",
                    reason="; ".join(errors)
                    if errors
                    else (
                        "Every independent vector passes Level 2 on PostgreSQL; DuckDB is unsupported."
                        if language == "sql"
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
                        else "Every independent vector passes Level 2."
                    ),
                    casesPassed=min(counts, default=0),
                )
            elif implementation["status"] != "not_implemented":
                cell.update(
                    status="unverified", reason="Native implementation has no result report."
                )
            cells[language] = cell
        from conformance.profile_matrix import profile_cells

        profiles = profile_cells(root, card, profile_reports)
        rows.append(
            {
                "id": card["id"],
                "title": card["title"],
                "revision": card["revision"],
                "status": card["status"],
                "languages": cells,
                **({"profiles": profiles} if profiles else {}),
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
    from conformance.profile_matrix import policy_obligations

    return {
        "policyObligations": policy_obligations(root)
        if any(r["id"].startswith("g36.szvav.") for r in rows)
        else {},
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
        "Stale evidence belongs to an earlier source/corpus revision. Unverified implementations "
        "have no report. Both block conformance; neither means a current numerical test failed.",
        "",
        "CDL/CXF cells marked not applicable are outside the current support scope, "
        "not missing implementations or failed tests. Their historical technical reasons are retained.",
        "",
        "| Rule | Review state | " + " | ".join(LANGUAGES) + " |",
        "|---|---|" + "---|" * len(LANGUAGES),
    ]
    for rule in matrix["rules"]:
        cells = [rule["languages"][lang]["status"] for lang in LANGUAGES]
        lines.append("| " + " | ".join([rule["id"], rule["status"]] + cells) + " |")
    for rule in matrix["rules"]:
        for profile_id, profile in rule.get("profiles", {}).items():
            if profile.get("conformanceLevel") != 1:
                continue
            lines += [
                "",
                f"## {rule['id']}: aggregate profile Level 1",
                "",
                profile_id,
                "",
                "Global language cells above remain separate from this aggregate-only evidence.",
                "",
                "| Language | Aggregate Level 1 status | Cases |",
                "|---|---|---|",
            ]
            for language, cell in profile["languages"].items():
                lines.append(
                    f"| {language} | {cell['status']} | {cell['casesPassed']}/{cell['casesRequired']} |"
                )
    lines.extend(
        ["", "Missing, stale, incomplete and failed reports cannot establish verification.", ""]
    )
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reports", nargs="*", type=Path)
    parser.add_argument("--out", type=Path, default=ROOT / "web/public/conformance.json")
    parser.add_argument("--markdown", type=Path, default=ROOT / "conformance/matrix.md")
    parser.add_argument("--profile-reports", nargs="*", type=Path, default=[])
    args = parser.parse_args()
    paths = args.reports or sorted((ROOT / "conformance/results").glob("*.json"))
    from conformance.profiles import load_profile_reports

    matrix = build_matrix(
        load_reports(paths), profile_reports=load_profile_reports(args.profile_reports, ROOT)
    )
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
        if cell["status"] in BLOCKING_STATUSES
    ]
    failures.extend(
        f"{rule['id']}/{profile}/{language}: {cell['reason']}"
        for rule in matrix["rules"]
        for profile, scope in rule.get("profiles", {}).items()
        for language, cell in scope["languages"].items()
        if cell["status"] in BLOCKING_STATUSES
    )
    for failure in failures:
        print(failure)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
