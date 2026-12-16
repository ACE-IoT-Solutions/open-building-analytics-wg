"""Distinct frozen OA-1 source branch/adapter probes; never runs a candidate."""

import argparse
import csv
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import re
import struct
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
DRAFT = ROOT / "docs/evidence/oa1-canonical-contract-draft-20261216"


def frozen(name, commit):
    folder = DRAFT / name / "_generated"
    body = (folder / "hand.json").read_bytes()
    original = subprocess.check_output(
        ["git", "show", commit + ":" + (folder / "hand.json").relative_to(ROOT).as_posix()],
        cwd=ROOT,
    )
    assert body == original
    assert (
        hashlib.sha256(body).hexdigest()
        == json.loads((folder / "freeze.json").read_bytes())["handSha256"]
    )
    return json.loads(body)


def quote(value):
    if value is None:
        return "NULL"
    return "'" + value.replace("'", "''") + "'" if isinstance(value, str) else repr(value)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--reviewed", required=True)
    parser.add_argument("--scope", choices=("branches15", "null-threshold11"), required=True)
    args = parser.parse_args()
    if args.scope == "branches15":
        assert args.reviewed == "ROOT_REVIEWED_NEW_OA1_BRANCH15"
        hand = frozen("branch-controls", "2ee79e12")
        hand_commit = "2ee79e12"
    else:
        assert args.reviewed == "ROOT_AUTHORIZED_NEW_OA1_NULL11"
        hand = frozen("null-threshold-controls", "6b9cda8d")
        hand_commit = "6b9cda8d"
    source = args.source.resolve()
    pins = json.loads(
        (
            ROOT / "docs/evidence/oa1-hand-authority-20261216/_generated/source-pins.json"
        ).read_bytes()
    )["files"]
    for pin in pins:
        assert (
            hashlib.sha256((source / pin["sourcePath"]).read_bytes()).hexdigest() == pin["sha256"]
        )
    out = args.out.resolve()
    out.mkdir(exist_ok=False)
    base = [
        "psql",
        "-X",
        "-q",
        "--no-psqlrc",
        "-v",
        "ON_ERROR_STOP=1",
        "postgresql://acedrew@127.0.0.1:55432/postgres",
    ]
    version = subprocess.run(
        base + ["-At", "-c", "SELECT version();"], text=True, capture_output=True
    )
    (out / "postgres-version.txt").write_text(version.stdout + version.stderr)
    assert version.returncode == 0 and "PostgreSQL 17.12" in version.stdout
    spec = importlib.util.spec_from_file_location(
        "original_oa1_branch", source / "sql/fdd/render_rule.py"
    )
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.dont_write_bytecode = True
    spec.loader.exec_module(module)
    records = []
    for case in hand["cases"]:
        request = case["request"]
        stage = out / "branches" / case["id"]
        stage.mkdir(parents=True)
        rendered = module.render(
            "OA-1", poll_seconds=request["pollSeconds"], overrides=request["params"]
        )
        (stage / "original-rendered.sql").write_text(rendered)
        sql = (
            "\\set VERBOSITY verbose\nBEGIN;\nSET LOCAL TIME ZONE 'UTC';\nSET LOCAL statement_timeout='10s';\n"
            + (source / "sql/fdd/input_contract.sql").read_text()
            + "\n"
        )
        for row in request["rows"]:
            sql += (
                "INSERT INTO history ("
                + ",".join('"' + key + '"' for key in row)
                + ") VALUES ("
                + ",".join(quote(v) for v in row.values())
                + ");\n"
            )
        sql += (
            "COPY ("
            + rendered.strip().removesuffix(";")
            + ") TO STDOUT WITH (FORMAT CSV, HEADER TRUE, NULL '\\N');\nROLLBACK;\n"
        )
        (stage / "execution.sql").write_text(sql)
        query = subprocess.run(base, input=sql, text=True, capture_output=True)
        (stage / "stdout.csv").write_text(query.stdout)
        (stage / "stderr.txt").write_text(query.stderr)
        wanted = case["expected"]
        actual = (
            [
                {key: None if value == "\\N" else value for key, value in row.items()}
                for row in csv.DictReader(io.StringIO(query.stdout))
            ]
            if query.returncode == 0
            else None
        )
        passed = (
            bool(query.returncode and wanted["sqlState"] in query.stderr)
            if "sqlState" in wanted
            else query.returncode == 0 and actual == [wanted]
        )
        records.append(
            {"id": case["id"], "sqlExit": query.returncode, "observedRows": actual, "pass": passed}
        )
    (out / "branches-receipt.json").write_text(
        json.dumps(
            {
                "scope": "FIRST " + args.scope + ", no original86 replay",
                "handCommit": hand_commit,
                "records": records,
            },
            indent=2,
        )
        + "\n"
    )
    if args.scope == "null-threshold11":
        assert all(record["pass"] for record in records)
        return
    adapters = frozen("adapter-controls", "6be748a9")
    from open_building_analytics.openfdd_profile._codec import SqlLiteral

    quantum = float.fromhex(adapters["quantum"])
    observed_adapters = []
    for case in adapters["cases"]:
        minutes = quantum * case["secondsUnits"] / 60.0
        effective = minutes * 60.0
        rendered = module.render("OA-1", overrides={"confirm_min": minutes})
        (out / (case["id"] + "-adapter.sql")).write_text(rendered)
        match = re.search(r"streak_elapsed >= ([^\s]+) THEN", rendered)
        assert match

        def bits(value):
            return struct.unpack(">Q", struct.pack(">d", value))[0]

        actual = {
            "minutesUnits": bits(minutes),
            "effectiveSecondsUnits": bits(effective),
            "renderedLiteral": match[1],
            "helperLiteral": SqlLiteral.from_float(effective).text,
            "originalFormatterLiteral": module._format_value(effective),
        }
        passed = (
            all(
                actual[k] == case[k]
                for k in ("minutesUnits", "effectiveSecondsUnits", "renderedLiteral")
            )
            and actual["helperLiteral"] == match[1] == actual["originalFormatterLiteral"]
        )
        observed_adapters.append({"id": case["id"], "observed": actual, "pass": passed})
    (out / "adapters-receipt.json").write_text(
        json.dumps(
            {
                "scope": "FIRST independent4 adapters, no detector query",
                "handCommit": "6be748a9",
                "records": observed_adapters,
            },
            indent=2,
        )
        + "\n"
    )
    assert all(r["pass"] for r in records + observed_adapters)


if __name__ == "__main__":
    main()
