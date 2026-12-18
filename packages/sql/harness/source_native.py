"""Explicit family CLI transport for twelve native source rules; no screening arithmetic."""

import json
import os
from pathlib import Path
import subprocess

SCHEDULE = {
    "openfdd." + slug for slug in ("sched-1", "sched-247", "sched-motor-offhrs", "short-cycle")
}
FIXED = {"openfdd.reset-1", "openfdd.trim-1", *("openfdd.econ-" + str(i) for i in range(1, 7))}
IDS = SCHEDULE | FIXED


def selected(card):
    return type(card) is dict and card.get("id") in IDS


def save(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())


def run_case(*, python, rule, backend, request_bytes, directory, dsn=None):
    """Return a full actual body only after exclusive byte/exit custody.

    The ordinary adapter passes independently assembled original request bytes; this
    module neither synthesizes expectations nor imports an existing source evaluator.
    """
    if rule not in IDS or backend not in ("postgres", "duckdb"):
        raise ValueError("Unknown ordinary source SQL route")
    directory = Path(directory).resolve()
    if directory.exists():
        raise FileExistsError("Refusing existing native source case output")
    directory.mkdir(parents=True)
    request = directory / "request.json"
    save(request, request_bytes)
    command = [str(python), "-I", "-B", "-m"]
    if rule in SCHEDULE:
        command += [
            "oba_source_sql.schedule_runtime.cli",
            "--rule",
            rule,
            "--profile",
            "oba-schedule-runtime-" + backend + "-v1",
            "--request",
            str(request),
        ]
    else:
        command += [
            "oba_source_sql.source_batch.cli",
            "--rule",
            rule,
            "--backend",
            backend,
            "--input",
            str(request),
        ]
    if backend == "postgres":
        if type(dsn) is not str or not dsn:
            raise ValueError("PostgreSQL route requires an owned explicit DSN")
        command += ["--dsn", dsn]
    command += ["--diagnostics-out", str(directory / "raw-fetch.jsonl")]
    save(directory / "command.json", json.dumps(command, ensure_ascii=True).encode() + b"\n")
    result = subprocess.run(command, cwd=directory, capture_output=True, check=False)
    save(directory / "stdout", result.stdout)
    save(directory / "stderr", result.stderr)
    save(directory / "exit.json", json.dumps({"exit": result.returncode}).encode() + b"\n")
    if result.returncode:
        raise ValueError("Native source SQL child failed; raw output retained")

    def invalid_constant(token):
        raise ValueError("Non-JSON native result constant: " + token)

    body = json.loads(result.stdout, parse_constant=invalid_constant)
    save(
        directory / "actual.json",
        json.dumps(body, ensure_ascii=True, allow_nan=False, indent=2).encode() + b"\n",
    )
    return body
