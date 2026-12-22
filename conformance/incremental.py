"""Execute affected native checks; reuse only complete, current, passing evidence.

Commands are argv templates, never shell strings. {rule}, {out}, and {workdir}
are substituted only when executing a genuine native runner. Legacy reports
cannot acquire scoped fingerprints without executing that runner again.
"""

import argparse
import fnmatch
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import tempfile

import jsonschema

from conformance.build_matrix import load_reports
from conformance.case_inventory import case_inventory
from conformance.evidence_inputs import rule_digest
from conformance.provenance import corpus_digest

ROOT = Path(__file__).resolve().parents[1]


def runtime_key(language, command):
    """Identify unpinned host toolchains and database versions before reuse."""
    if language in {"rust", "cdl"}:
        return subprocess.check_output(["rustc", "--version"], text=True).strip()
    if language == "r":
        return subprocess.check_output(["Rscript", "--version"], text=True).strip()
    if language == "sql":
        from packages.sql.harness.catalog import runtime_version
        import duckdb

        engine = command[command.index("--engine") + 1] if "--engine" in command else "duckdb"
        dsn = (
            command[command.index("--dsn") + 1]
            if "--dsn" in command
            else os.getenv("OBA_POSTGRES_DSN")
        )
        return platform.python_version() + "/" + runtime_version(engine, dsn, duckdb.__version__)
    return platform.python_version()


def context_digest(language, command, runtime):
    execution = {
        name: os.getenv(name)
        for name in (
            "RUSTFLAGS",
            "CARGO_ENCODED_RUSTFLAGS",
            "CARGO_BUILD_TARGET",
            "PYTHONPATH",
            "PYTHONOPTIMIZE",
            "NPY_DISABLE_CPU_FEATURES",
            "TZ",
            "LC_ALL",
            "LANG",
        )
    }
    return hashlib.sha256(
        json.dumps(
            [language, command, runtime, platform.system(), platform.machine(), execution],
            sort_keys=True,
            separators=(",", ":"),
        ).encode()
    ).hexdigest()


def passing_rows(rows, required, known):
    ids = [r["caseId"] for r in rows]
    return (
        bool(required)
        and required <= set(ids) <= known
        and len(ids) == len(set(ids))
        and all(r["pass"] and not r["differences"] and r["level"] == 2 for r in rows)
    )


def read_cache(path, root):
    if not path.exists():
        return None
    try:
        return load_reports([path], root)[0]
    except (ValueError, KeyError, OSError, jsonschema.ValidationError):
        return None


def atomic_write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False) as handle:
        temporary = Path(handle.name)
        json.dump(value, handle, indent=2, allow_nan=False)
        handle.write("\n")
    try:
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def execute(command, root, rule, folder):
    out = folder / "results.json"
    if out.exists():
        raise ValueError("Native execution output already exists; choose a fresh work directory")
    argv = [
        part.replace("{rule}", rule).replace("{out}", str(out)).replace("{workdir}", str(folder))
        for part in command
    ]
    result = subprocess.run(argv, cwd=root, check=False)
    if not out.is_file():
        raise ValueError(f"Native runner produced no report (exit {result.returncode})")
    if result.returncode not in (0, 1):
        raise ValueError(f"Native runner failed (exit {result.returncode})")
    return json.loads(out.read_bytes()), result.returncode


def run_global(
    root,
    language,
    out,
    command,
    *,
    pattern="*",
    force=False,
    runtime=None,
    batch=False,
    work_dir=None,
    artifacts=(),
    affected=None,
):
    if affected is not None and batch:
        raise ValueError("Scoped campaigns require a per-rule native command")
    if affected is not None:
        if isinstance(affected, str) or not all(isinstance(rule, str) for rule in affected):
            raise ValueError("Affected rules must be a collection of rule IDs")
        affected = set(affected)
    if artifacts:
        from conformance.evidence_artifacts import owned_output

        for artifact in artifacts:
            owned_output(root, language, artifact)
    cards = {}
    sql_engine = None
    if language == "sql":
        sql_engine = command[command.index("--engine") + 1] if "--engine" in command else "duckdb"
    excluded = []
    known = set()
    for path in sorted((root / "rules").rglob("card.yaml")):
        card = json.loads(path.read_bytes())
        known.add(card["id"])
        impl = card["implementations"][language]
        if (
            fnmatch.fnmatchcase(card["id"], pattern)
            and impl["status"] != "not_implemented"
            and not (language == "cdl" and not impl["expressible"])
        ):
            if sql_engine is not None:
                from conformance.sql_engines import supported

                if not supported(card, sql_engine):
                    excluded.append(card["id"])
                    continue
            if card["id"] in cards:
                raise ValueError("Duplicate rule identity")
            cards[card["id"]] = (path, card)
    if excluded:
        print(f"sql ({sql_engine}): {len(excluded)} PostgreSQL-only contracts excluded")
    if affected is not None and affected - known:
        raise ValueError(f"Unknown affected rules: {sorted(affected - known)}")
    if not cards:
        raise ValueError("Selector has no supported native implementation")
    if batch and pattern != "*":
        raise ValueError("Batch execution requires the complete native rule selection")
    before = {rule: rule_digest(root, path, language) for rule, (path, _) in cards.items()}
    context = context_digest(
        language, [*command, *artifacts], runtime or runtime_key(language, command)
    )
    cached = read_cache(out, root)
    reusable, rows = {}, {}
    preserved_digests = {}
    preserved_context = True
    if affected is not None and cached:
        # Keep unrelated receipts exactly as observed, including stale/failing rows.
        # They must never acquire this campaign's new fingerprints or runtime identity.
        for rule in cards.keys() - set(affected):
            if rule in cached.get("ruleDigests", {}):
                rows[rule] = [r for r in cached["results"] if r["ruleId"] == rule]
                preserved_digests[rule] = cached["ruleDigests"][rule]
                preserved_context &= cached.get("cacheContext") == context
    if cached and cached["language"] == language and cached.get("cacheContext") == context:
        for rule, (path, card) in cards.items():
            own = [r for r in cached["results"] if r["ruleId"] == rule]
            if (
                not force
                and cached.get("ruleDigests", {}).get(rule) == before[rule]
                and not cached.get("_staleRules", {}).get(rule, True)
                and passing_rows(own, *case_inventory(root, path, card))
            ):
                reusable[rule] = before[rule]
                rows[rule] = own
    pending = sorted(cards.keys() - reusable.keys())
    if affected is not None:
        pending = sorted(set(pending) & set(affected))
    if not pending and artifacts:
        from conformance.evidence_artifacts import restore

        if cached is None or not restore(
            root, language, artifacts, cached.get("artifactDigests", {})
        ):
            pending = sorted(cards)
    if not pending:
        for rule, (path, _) in cards.items():
            if rule_digest(root, path, language) != before[rule]:
                raise ValueError("Evidence inputs changed while validating cache")
        print(f"{language}: reused {len(reusable)} current rule reports; executed 0")
        return 0
    if batch:
        pending = sorted(cards)
    elif work_dir and len(pending) > 1:
        raise ValueError("Retained work directories require one pending rule or a batch campaign")
    engine = cached.get("engine") if cached and cached.get("cacheContext") == context else None
    exit_code = 0
    for selected in ["*"] if batch else pending:
        with tempfile.TemporaryDirectory(prefix="oba-native-evidence-") as temporary:
            folder = Path(work_dir) if work_dir else Path(temporary)
            folder.mkdir(parents=True, exist_ok=True)
            produced, native_exit = execute(command, root, selected, folder)
            jsonschema.validate(
                produced, json.loads((root / "conformance/results.schema.json").read_bytes())
            )
            keys = [(r["ruleId"], r["caseId"]) for r in produced["results"]]
            if len(keys) != len(set(keys)) or any(
                r["pass"] and r["differences"] for r in produced["results"]
            ):
                raise ValueError("Native runner returned duplicate or contradictory results")
            if native_exit and all(r["pass"] for r in produced["results"]):
                raise ValueError("Native runner failed despite passing rows; no cache published")
            if produced["language"] != language:
                raise ValueError("Native runner returned a different language")
            if {r["ruleId"] for r in produced["results"]} != (set(cards) if batch else {selected}):
                raise ValueError("Native runner returned a different rule membership")
            if engine is not None and produced.get("engine") != engine:
                raise ValueError("Native runner changed database engine")
            engine = produced.get("engine")
            for rule in pending if batch else [selected]:
                path, card = cards[rule]
                if rule_digest(root, path, language) != before[rule]:
                    raise ValueError("Native evidence inputs changed during execution")
                own = [r for r in produced["results"] if r["ruleId"] == rule]
                rows[rule] = own
                if not passing_rows(own, *case_inventory(root, path, card)):
                    exit_code = 1
            exit_code |= native_exit
    # Never carry unexecuted legacy rows into a report with new fingerprints.
    digests = {rule: preserved_digests.get(rule, before[rule]) for rule in rows}
    for rule, (path, _) in cards.items():
        if rule_digest(root, path, language) != before[rule]:
            raise ValueError("Evidence inputs changed before publication")
    report = dict(
        language=language,
        corpusDigest=corpus_digest(root, language),
        ruleDigests=digests,
        results=[r for rule in sorted(rows) for r in rows[rule]],
    )
    if preserved_context:
        report["cacheContext"] = context
    if engine:
        report["engine"] = engine
    if artifacts:
        from conformance.evidence_artifacts import snapshot

        report["artifactDigests"] = snapshot(root, language, artifacts)
    atomic_write(out, report)
    print(f"{language}: reused {len(cards) - len(pending)}; executed {len(pending)} rules")
    return exit_code


def run_profile(root, language, profile, out, command, *, force=False, runtime=None):
    from conformance.profiles import profile_digest, validate_report

    context = context_digest(language, command, runtime or runtime_key(language, command))
    if not force and out.exists():
        try:
            cached = json.loads(out.read_bytes())
            if (
                cached.get("cacheContext") == context
                and cached["language"] == language
                and cached["evaluationProfile"] == profile
                and validate_report(cached, root)
                and all(r["pass"] and not r["differences"] for r in cached["results"])
            ):
                print(f"{language}/{profile}: reused current complete profile; executed 0")
                return 0
        except (ValueError, KeyError, OSError, jsonschema.ValidationError):
            pass
    before = profile_digest(root, language, profile)
    with tempfile.TemporaryDirectory(prefix="oba-profile-evidence-") as folder:
        produced, code = execute(command, root, "*", Path(folder))
    if (
        produced["language"] != language
        or produced["evaluationProfile"] != profile
        or not validate_report(produced, root)
        or profile_digest(root, language, profile) != before
    ):
        raise ValueError("Native profile evidence is mismatched or changed during execution")
    if code and all(r["pass"] for r in produced["results"]):
        raise ValueError("Native profile producer failed; no cache published")
    produced["cacheContext"] = context
    atomic_write(out, produced)
    return int(bool(code) or any(not r["pass"] for r in produced["results"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument(
        "--language", required=True, choices=("python", "rust", "sql", "r", "axon", "cdl")
    )
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--rules", default="*")
    parser.add_argument("--change-plan", type=Path)
    parser.add_argument("--profile")
    parser.add_argument(
        "--force", action="store_true", default=os.getenv("OBA_CONFORMANCE_FORCE") == "1"
    )
    parser.add_argument("--batch", action="store_true")
    parser.add_argument("--work-dir", type=Path)
    parser.add_argument("--runtime-key")
    parser.add_argument("--artifact", action="append", default=[])
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    if (
        not args.change_plan
        and os.getenv("OBA_CI_CHANGE_PLAN")
        and args.root.resolve() == ROOT.resolve()
    ):
        args.change_plan = Path(os.environ["OBA_CI_CHANGE_PLAN"])
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    if not command or not any("{out}" in c or "{workdir}" in c for c in command):
        parser.error("native argv must contain {out} or {workdir}")
    if args.profile:
        if args.rules != "*" or args.batch or args.work_dir or args.artifact:
            parser.error("profile campaigns run their complete manifest with fresh output")
        return run_profile(
            args.root,
            args.language,
            args.profile,
            args.out,
            command,
            force=args.force,
            runtime=args.runtime_key,
        )
    if not args.batch and not any("{rule}" in c for c in command):
        parser.error("per-rule native argv must contain {rule}")
    if args.artifact and not args.batch:
        parser.error("retained parity artifacts require a complete batch campaign")
    return run_global(
        args.root,
        args.language,
        args.out,
        command,
        pattern=args.rules,
        force=args.force,
        runtime=args.runtime_key,
        batch=args.batch,
        work_dir=args.work_dir,
        artifacts=args.artifact,
        affected=(
            json.loads(args.change_plan.read_bytes())["rules"][args.language]
            if args.change_plan and not args.force and not args.batch
            else None
        ),
    )


if __name__ == "__main__":
    raise SystemExit(main())
