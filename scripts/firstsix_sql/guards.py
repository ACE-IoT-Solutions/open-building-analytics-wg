"""Physical package refusals before payload/DSN and CLI request-file access."""

import json
import os
from pathlib import Path
import subprocess
import sys
import psycopg
from importlib import import_module
from typing import Any, cast

native = cast(Any, import_module("oba_ahu_screening_sql"))
evaluate, ScreeningSQLError, binding = native.evaluate, native.ScreeningSQLError, native.binding

variant, output = sys.argv[1], Path(sys.argv[2])
expected = {"nim": "not_implemented", "bad": "invalid_card", "positive": "unsupported_engine"}[
    variant
]


def forbidden(*_, **__):
    raise AssertionError("Database transport was touched")


class Poison:
    def __iter__(self):
        raise AssertionError("Payload was touched")

    def __bool__(self):
        raise AssertionError("DSN was touched")


psycopg.connect = forbidden
rows = []
for rule in binding.IDS:
    try:
        evaluate(
            rule,
            Poison(),
            Poison(),
            Poison(),
            screening_binding=Poison(),
            dsn=Poison(),
            engine="duckdb" if variant == "positive" else "postgres",
        )
    except ScreeningSQLError as error:
        assert error.code == expected, (rule, error.code)
    else:
        raise AssertionError(rule)
    command = [
        sys.executable,
        "-I",
        "-m",
        "oba_ahu_screening_sql",
        "--rule",
        rule,
        "--request",
        "/NONEXISTENT/poison",
        "--dsn",
        "must-not-connect",
    ]
    if os.environ.get("OBA_SCREENING_ARCHIVE_HOME"):
        launcher = "import runpy,sys;sys.path.insert(0,sys.argv.pop(1));runpy.run_module('oba_ahu_screening_sql',run_name='__main__')"
        command = [
            sys.executable,
            "-I",
            "-c",
            launcher,
            os.environ["OBA_SCREENING_ARCHIVE_HOME"],
            *command[4:],
        ]
    if variant == "positive":
        command += ["--engine", "duckdb"]
    process = subprocess.run(command, text=True, capture_output=True)
    assert process.returncode != 0 and json.loads(process.stderr)["error"]["code"] == expected, (
        process.stderr
    )
    rows.append(dict(ruleId=rule, apiPrepayloadAndDsn=True, cliPrefile=True, code=expected))
output.write_text(json.dumps(rows, indent=2) + "\n")
print(variant, "6 physical API+CLI refusal guards PASS")
