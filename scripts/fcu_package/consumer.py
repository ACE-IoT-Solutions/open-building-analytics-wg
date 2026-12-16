"""Verify physical installed FCU artifacts using independent source-only authorities."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import zipfile
from typing import Any


def command(argv, *, request, cwd, name):
    done = subprocess.run(argv, input=request, text=True, capture_output=True, cwd=cwd)
    (cwd / (name + ".stdout")).write_text(done.stdout)
    (cwd / (name + ".stderr")).write_text(done.stderr)
    return done


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--mode", choices=("python", "core", "cli"), required=True)
    parser.add_argument("--binary", type=Path)
    parser.add_argument("--wheel", type=Path)
    args = parser.parse_args()
    root, out = args.root.resolve(), args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    assert not Path.cwd().resolve().is_relative_to(root)
    sys.path.insert(0, str(root))  # Source authority only; never packages/python/src.
    from conformance.unitary_fcu import IDS, native_cases, compare
    from conformance.unitary_fcu_scoped import cases, differences

    corpus = [case for rule in IDS for case in [*native_cases(root, rule), *cases(root, rule)]]
    assert len(corpus) == len({case["id"] for case in corpus}) == 272
    receipt: dict[str, Any] = {"mode": args.mode, "physicalExternalFixture": True, "records": []}
    python_api = None
    if args.mode == "python":
        import open_building_analytics as oba
        from open_building_analytics.cards import card_paths
        from open_building_analytics.unitary_fcu.public import evaluate_request

        installed = Path(oba.__file__).resolve()
        assert installed.is_relative_to(Path(sys.prefix).resolve())
        assert not installed.is_relative_to(root)
        bundled = {json.loads(p.read_bytes())["id"]: p for p in card_paths()}
        for card in root.glob("rules/*/*/card.yaml"):
            expected = json.loads(card.read_bytes())
            assert bundled[expected["id"]].read_bytes() == card.read_bytes()
        assert args.wheel is not None
        with zipfile.ZipFile(args.wheel) as archive:
            for source in (root / "packages/python/src/open_building_analytics").rglob("*"):
                if (
                    source.is_file()
                    and source.suffix != ".pyc"
                    and "__pycache__" not in source.parts
                ):
                    name = source.relative_to(root / "packages/python/src").as_posix()
                    assert archive.read(name) == source.read_bytes(), name
        receipt["wheelSha256"] = hashlib.sha256(args.wheel.read_bytes()).hexdigest()
        receipt["bundledCardsRawByteExact"] = len(bundled)
        python_api = evaluate_request
    else:
        assert args.binary is not None
        receipt["binarySha256"] = hashlib.sha256(args.binary.read_bytes()).hexdigest()
    for rule in IDS:
        records = [case for case in corpus if case["ruleId"] == rule]
        if args.mode == "core":
            payload = "".join(
                json.dumps({"id": c["id"], "ruleId": rule, "request": c["request"]}) + "\n"
                for c in records
            )
            done = command([str(args.binary)], request=payload, cwd=out, name=rule)
            assert done.returncode == 0
            rows = [json.loads(line) for line in done.stdout.splitlines()]
            assert [row["id"] for row in rows] == [c["id"] for c in records]
            actuals = [row["output"] for row in rows]
        else:
            argv = (
                [sys.executable, "-I", "-m", "open_building_analytics.unitary_fcu", rule]
                if args.mode == "python"
                else [str(args.binary), "unitary-fcu", "--rule", rule]
            )
            assert all(len(c["request"].splitlines()) == 1 for c in records)
            done = command(
                argv,
                request="".join(c["request"].rstrip("\n") + "\n" for c in records),
                cwd=out,
                name=rule,
            )
            actuals = [json.loads(line) for line in done.stdout.splitlines()]
            assert len(actuals) == len(records)
            assert done.returncode in (0, 1)  # Refusal cases make the native JSONL CLI exit 1.
        for case, actual in zip(records, actuals, strict=True):
            errors = (
                differences(actual, case) if "scope" in case else compare(actual, case["expected"])
            )
            assert not errors, (case["id"], errors)
            if python_api is not None:
                api_output = python_api(rule, case["request"])
                errors = (
                    differences(api_output, case)
                    if "scope" in case
                    else compare(api_output, case["expected"])
                )
                assert not errors, (case["id"], errors)
            receipt["records"].append(
                {
                    "id": case["id"],
                    "ruleId": rule,
                    "scope": case.get("scope", "full-native"),
                    "pass": True,
                }
            )
    receipt["scopeCounts"] = dict(Counter(row["scope"] for row in receipt["records"]))
    receipt["strictLegacyFullConflicts"] = {
        "count": 13,
        "status": "retained; not converted to passes",
    }
    (out / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")


if __name__ == "__main__":
    main()
