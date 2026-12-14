"""SQL classifier adapter: structural validation, typed transport and literal comparison only.

JSON binding validation and UTC text validation are adapter responsibilities. All per-row fan
proof, value-domain, topology, state and ambiguity decisions execute in native portable SQL.
"""

import argparse
import csv
from collections.abc import Mapping
from datetime import datetime
import json
import os
from pathlib import Path
import sys
from typing import Any, cast

import duckdb

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from packages.sql.harness.classifier_config import (  # noqa: E402
    csv_number,
    finite,
    flatten,
    pointer,
    validate,
)

QUERY = ROOT / "packages/sql/classifiers/g36_mzvav.sql"


def error(code, path):
    return {"error": {"code": code, "path": path}}


def _vector(value):
    return (
        not isinstance(value, (str, bytes, Mapping))
        and hasattr(value, "__len__")
        and hasattr(value, "__getitem__")
        and getattr(value, "ndim", 1) == 1
    )


def classify(binding, timestamps, columns, engine="duckdb", dsn=None):
    """Return the exact classifier machine envelope for typed timestamps/aligned columns."""
    invalid = validate(binding)
    if invalid is not None:
        return error("invalid_configuration", invalid)
    config, required = flatten(binding)
    if not isinstance(columns, Mapping):
        return error("invalid_input_shape", "/columns")
    missing = sorted("/columns/" + pointer(name) for name in required - columns.keys())
    if missing:
        return error("missing_column", missing[0])
    if not _vector(timestamps):
        return error("invalid_input_shape", "/timestamps")
    lengths = sorted(
        "/columns/" + pointer(name)
        for name, values in columns.items()
        if not _vector(values) or len(values) != len(timestamps)
    )
    if lengths:
        return error("invalid_input_shape", lengths[0])
    normalized_times = [finite(value) for value in timestamps]
    previous: float | None = None
    for index, timestamp in enumerate(normalized_times):
        if timestamp is None or (previous is not None and timestamp <= previous):
            return error("invalid_timestamp", f"/rows/{index}")
        previous = timestamp
    # DB-API cursor protocols disagree across engines; all statements below are trusted
    # literals/checked-in SQL and observation/config values use bound placeholders.
    connection: Any
    cursor: Any
    if engine == "postgres":
        import psycopg

        selected_dsn = dsn or os.environ.get("OBA_POSTGRES_DSN")
        if not selected_dsn:
            raise ValueError("PostgreSQL DSN required")
        connection = psycopg.connect(selected_dsn)
        connection.execute("SET client_encoding TO 'UTF8'")
        placeholder = "%s"
    elif engine == "duckdb":
        connection = duckdb.connect()
        placeholder = "?"
    else:
        raise ValueError(f"unknown SQL engine: {engine}")
    try:
        cursor = cast(Any, connection.cursor())
        cursor.execute(
            "CREATE TEMP TABLE classifier_config (mode VARCHAR, fan_source VARCHAR, "
            "fan_column VARCHAR, fan_threshold DOUBLE PRECISION, state_column VARCHAR, "
            "topology VARCHAR, heating_installed BOOLEAN, heating_column VARCHAR, "
            "cooling_installed BOOLEAN, cooling_column VARCHAR, damper_column VARCHAR, "
            "endpoint_column VARCHAR, endpoint_constant DOUBLE PRECISION)"
        )
        cursor.execute(
            "INSERT INTO classifier_config VALUES (" + ",".join([placeholder] * 13) + ")", config
        )
        cursor.execute(
            "CREATE TEMP TABLE classifier_rows (row_index INTEGER, timestamp_seconds DOUBLE PRECISION)"
        )
        cursor.execute(
            "CREATE TEMP TABLE classifier_observations "
            "(row_index INTEGER, column_name VARCHAR, value DOUBLE PRECISION)"
        )
        if len(timestamps):
            cursor.executemany(
                "INSERT INTO classifier_rows VALUES (" + placeholder + "," + placeholder + ")",
                list(enumerate(normalized_times)),
            )
            observations = [
                (index, name, finite(value))
                for name, values in columns.items()
                for index, value in enumerate(values)
            ]
            if observations:
                cursor.executemany(
                    "INSERT INTO classifier_observations VALUES ("
                    + ",".join([placeholder] * 3)
                    + ")",
                    observations,
                )
        cursor.execute(QUERY.read_text())
        cursor.execute(
            "SELECT state, assessment, reason, input FROM classifier_output ORDER BY row_index"
        )
        return {
            "rows": [
                dict(zip(("state", "assessment", "reason", "input"), row))
                for row in cursor.fetchall()
            ]
        }
    finally:
        connection.close()


def classify_csv(binding, path, engine="duckdb", dsn=None):
    """CSV text adapter; invalid UTC/parse cells become invalid typed timestamp evidence."""
    with Path(path).open() as stream:
        reader = csv.DictReader(stream)
        rows = list(reader)
        names = [name for name in reader.fieldnames or [] if name != "timestamp_utc"]
    timestamps = []
    for row in rows:
        try:
            stamp = datetime.fromisoformat(row["timestamp_utc"].replace("Z", "+00:00"))
            offset = stamp.utcoffset()
            timestamps.append(
                stamp.timestamp() if offset is not None and offset.total_seconds() == 0 else None
            )
        except (ValueError, TypeError, KeyError, OverflowError):
            timestamps.append(None)
    columns = {name: [csv_number(row.get(name)) for row in rows] for name in names}
    return classify(binding, timestamps, columns, engine, dsn)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine", choices=["duckdb", "postgres"], default="duckdb")
    parser.add_argument("--dsn", default=os.environ.get("OBA_POSTGRES_DSN"))
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.engine == "postgres" and not args.dsn:
        parser.error("PostgreSQL requires --dsn or OBA_POSTGRES_DSN")
    results = []
    for path in sorted((ROOT / "classifiers/g36-mzvav/vectors").glob("*/case.json")):
        case = json.loads(path.read_text())
        expected = json.loads((path.parent / "expected.json").read_text())
        actual = classify_csv(case["binding"], path.parent / "input.csv", args.engine, args.dsn)
        results.append({"caseId": case["id"], "pass": actual == expected, "actual": actual})
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps({"engine": args.engine, "results": results}, indent=2) + "\n")
    passed = sum(result["pass"] for result in results)
    print(f"SQL classifier ({args.engine}): {passed}/{len(results)} passed")
    for result in results:
        if not result["pass"]:
            print(result["caseId"], result["actual"])
    return int(passed != len(results) or not results)


if __name__ == "__main__":
    sys.exit(main())
