"""Original pinned OA-1 renderer/PG comparison; requires independent Root review first."""

import argparse
import csv
from decimal import Decimal, localcontext
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[2]
PACKET = ROOT / "docs/evidence/oa1-hand-authority-20261216"
FREEZE_COMMIT = "5e5f112f"


def quote(value):
    if value is None:
        return "NULL"
    if isinstance(value, str):
        return "'" + value.replace("'", "''") + "'"
    return repr(value)


def compare(actual, expected, arithmetic):
    wanted = {r["equipment_id"]: r for r in expected["rows"]}
    rows = {r["equipment_id"]: r for r in actual}
    errors = []
    if rows.keys() != wanted.keys() or len(actual) != len(rows):
        return ["equipment membership/duplicate differs"]
    exact = {r["equipment_id"]: r for r in arithmetic["exactRationalRows"]}
    with localcontext() as context:
        context.prec = 80
        for equipment, row in rows.items():
            for key in expected["columns"][1:]:
                if wanted[equipment][key] is None:
                    if row[key] is not None:
                        errors.append(f"{equipment}/{key}: expectedNULL")
                    continue
                if row[key] is None:
                    errors.append(f"{equipment}/{key}: unexpectedNULL")
                    continue
                parts = exact[equipment][key].split("/")
                value = Decimal(parts[0]) / Decimal(parts[1] if len(parts) > 1 else 1)
                bound = Decimal("1e-12" if key == "fault_pct" else "1e-15")
                if abs(Decimal(row[key]) - value) > bound:
                    errors.append(f"{equipment}/{key}: {row[key]} != rational{value}")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--reviewed", required=True)
    parser.add_argument("--python", type=Path, required=True)
    parser.add_argument("--dsn", default="postgresql://acedrew@127.0.0.1:55432/postgres")
    args = parser.parse_args()
    assert args.reviewed == "ROOT_REVIEWED_OA1_HAND86", "Independent Root review required"
    out = args.out.resolve()
    if shutil.disk_usage(out.parent).free < 3 * 1024**3:
        raise RuntimeError("Pause below3GiB headroom")
    out.mkdir(exist_ok=False)
    freeze_path = PACKET / "_generated/hand-freeze.json"
    original = subprocess.check_output(
        ["git", "show", FREEZE_COMMIT + ":" + freeze_path.relative_to(ROOT).as_posix()], cwd=ROOT
    )
    assert freeze_path.read_bytes() == original
    for pin in json.loads(original)["files"]:
        assert hashlib.sha256((ROOT / pin["path"]).read_bytes()).hexdigest() == pin["sha256"]
    context = out / "source"
    for pin in json.loads((PACKET / "_generated/source-pins.json").read_bytes())["files"]:
        body = (ROOT / pin["path"]).read_bytes()
        assert hashlib.sha256(body).hexdigest() == pin["sha256"]
        path = context / pin["sourcePath"]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(body)
    env = os.environ.copy()
    env.update(PYTHONNOUSERSITE="1", PYTHONDONTWRITEBYTECODE="1")
    metadata = subprocess.run(
        ["psql", "-X", "-q", "--no-psqlrc", "-At", args.dsn, "-c", "SELECT version();"],
        text=True,
        capture_output=True,
        check=False,
    )
    (out / "postgres-version.stdout").write_text(metadata.stdout)
    (out / "postgres-version.stderr").write_text(metadata.stderr)
    assert metadata.returncode == 0 and "PostgreSQL 17.12" in metadata.stdout, (
        "Expected reviewed owned PostgreSQL17.12"
    )
    review = Path("/tmp/oba-oa1-root-hand-review-20261216")
    assert review.is_dir(), "Independent review receipt missing"
    shutil.copytree(review, out / "root-hand-review")
    renderer = context / "sql/fdd/render_rule.py"
    ddl = (context / "sql/fdd/input_contract.sql").read_text()
    records = []
    cases = json.loads((PACKET / "_generated/index.json").read_bytes())["cases"]
    for c in cases:
        case_dir = PACKET / "_generated" / c["id"]
        request = json.loads((case_dir / "request.json").read_bytes())
        expected = json.loads((case_dir / "expected.json").read_bytes())
        arithmetic = json.loads((case_dir / "arithmetic.json").read_bytes())
        stage = out / c["id"]
        stage.mkdir()
        rendered = subprocess.run(
            [
                str(args.python),
                str(renderer),
                "OA-1",
                "--poll-seconds",
                str(request["pollSeconds"]),
                "--params",
                json.dumps(request["params"]),
            ],
            env=env,
            text=True,
            capture_output=True,
            check=False,
        )
        (stage / "renderer.stdout").write_text(rendered.stdout)
        (stage / "renderer.stderr").write_text(rendered.stderr)
        result = dict(id=c["id"], rendererExit=rendered.returncode)
        if "rendererError" in expected:
            reason = expected["rendererError"]
            # Original CLI catches Python exceptions and argparse prints only the message.
            # Exception class remains source evidence, never invented as observed stderr.
            result["pythonApiExpectedType"] = reason["type"]
            result["pythonExceptionClassObserved"] = False
            result["differences"] = (
                []
                if rendered.returncode == 2 and reason["messageContains"] in rendered.stderr
                else ["renderer CLI refusal differs"]
            )
            records.append(result)
            continue
        if rendered.returncode:
            result["differences"] = ["source renderer failed before SQL"]
            records.append(result)
            continue
        (stage / "original-rendered.sql").write_text(rendered.stdout)
        sql = (
            "\\set VERBOSITY verbose\nBEGIN;\nSET LOCAL TIME ZONE 'UTC';\nSET LOCAL statement_timeout='10s';\n"
            + ddl
            + "\n"
        )
        for name in request["omittedColumns"]:
            assert name in {
                "mixed_air_temperature",
                "return_air_temperature",
                "outdoor_air_intake_temperature",
                "supply_fan_operating_status",
                "outdoor_air_intake_minimum",
            }
            sql += 'ALTER TABLE history DROP COLUMN "' + name + '";\n'
        for row in request["rows"]:
            names = list(row)
            sql += (
                "INSERT INTO history ("
                + ",".join('"' + k + '"' for k in names)
                + ") VALUES ("
                + ",".join(quote(row[k]) for k in names)
                + ");\n"
            )
        sql += (
            "COPY ("
            + rendered.stdout.strip().removesuffix(";")
            + ") TO STDOUT WITH (FORMAT CSV, HEADER TRUE, NULL '\\N');\nROLLBACK;\n"
        )
        (stage / "execution.sql").write_text(sql)
        query = subprocess.run(
            ["psql", "-X", "-q", "--no-psqlrc", "-v", "ON_ERROR_STOP=1", args.dsn],
            input=sql,
            text=True,
            capture_output=True,
            check=False,
        )
        (stage / "stdout.csv").write_text(query.stdout)
        (stage / "stderr.txt").write_text(query.stderr)
        result["sqlExit"] = query.returncode
        if "sqlState" in expected:
            result["differences"] = (
                []
                if query.returncode and expected["sqlState"] in query.stderr
                else ["SQL refusal differs"]
            )
        elif query.returncode:
            result["differences"] = ["original source SELECT failed"]
        else:
            reader = csv.DictReader(io.StringIO(query.stdout))
            actual = [{k: None if v == "\\N" else v for k, v in row.items()} for row in reader]
            result["actual"] = actual
            if reader.fieldnames != expected["columns"]:
                result["differences"] = ["exact output columns differ"]
            elif expected.get("sourceOrderingAmbiguous"):
                result["excludedOrderingControl"] = True
                result["differences"] = []
                result["note"] = "Observed only; excluded from deterministic golden qualification"
            else:
                result["differences"] = compare(actual, expected, arithmetic)
        records.append(result)
        (out / "progress.json").write_text(json.dumps(records, indent=2) + "\n")
    (out / "receipt.json").write_text(
        json.dumps(
            dict(
                sourceCommit="16b34032255f76fc4ff527c094c1b63f6f7085bd",
                handCommit=FREEZE_COMMIT,
                records=records,
                expectationsRewritten=False,
                nativeCandidateExecuted=False,
                originalIntakeUnmodified=True,
            ),
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    main()
