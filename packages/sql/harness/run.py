"""Execute native SQL against golden vectors; contains transport and comparison only."""

import argparse
import csv
from datetime import datetime, timezone
import fnmatch
import json
import math
import os
from pathlib import Path
import sys
from typing import Any, cast

import duckdb

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from conformance.provenance import corpus_digest  # noqa: E402
from packages.sql.harness import aircx, apar, independent, source_profile, source_screening, vpacc  # noqa: E402
from packages.sql.harness.classifier_config import csv_number  # noqa: E402

SQL = ROOT / "packages/sql"
RULES = {
    "g36.mzvav.fc01": "g36/mzvav/fc01",
    "g36.mzvav.fc02": "g36/mzvav/fc02",
    "g36.mzvav.fc03": "g36/mzvav/fc03",
    "g36.mzvav.fc04": "g36/mzvav/fc04",
    "g36.mzvav.fc05": "g36/mzvav/fc05",
    "g36.mzvav.fc06": "g36/mzvav/fc06",
    "g36.mzvav.fc07": "g36/mzvav/fc07",
    "g36.mzvav.fc08": "g36/mzvav/fc08",
    "g36.mzvav.fc09": "g36/mzvav/fc09",
    "g36.mzvav.fc10": "g36/mzvav/fc10",
    "g36.mzvav.fc11": "g36/mzvav/fc11",
    "g36.mzvav.fc12": "g36/mzvav/fc12",
    "g36.mzvav.fc13": "g36/mzvav/fc13",
    "g36.mzvav.fc14": "g36/mzvav/fc14",
    "g36.mzvav.fc15": "g36/mzvav/fc15",
    "oba.sensor.flatline": "oba/sensor/flatline",
}
ROLES = [
    "supply_fan_operating_status",
    "discharge_air_static_pressure",
    "discharge_air_static_pressure_setpoint",
    "supply_fan_speed_command",
    "operating_state",
    "sensor_value",
    "zone_group_mode_last_changed_at",
]
PARAMETERS = [
    "maxGapSeconds",
    "holdoffSeconds",
    "confirmationSeconds",
    "coverageFloor",
    "smoothingSeconds",
    "pressureError",
    "fullLoadThreshold",
    "fanSpeedError",
    "windowSeconds",
    "maxTransitions",
    "rangeTolerance",
    "modeDelaySeconds",
    "testModeStartedAt",
    "testModeDurationSeconds",
]


def finite(cell):
    if cell is None or cell == "":
        return None
    value = float(cell)
    return value if math.isfinite(value) else None


def load_rows(path: Path, card: dict) -> Any:
    if source_screening.matches(card):
        source_screening.validate(card)
        return source_screening.load(path)
    if source_profile.is_source(card):
        return source_profile.load(path)
    if card["id"] in independent.RULES:
        return independent.load_rows(path, card)
    with path.open() as stream:
        reader = csv.DictReader(stream)
        required = {role["name"] for role in card["roles"]["required"]}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError("missing required role columns")
        rows = []
        previous = None
        for row in reader:
            stamp = datetime.fromisoformat(row["timestamp_utc"].replace("Z", "+00:00"))
            offset = stamp.utcoffset()
            if offset is None or offset.total_seconds() != 0:
                raise ValueError("timestamp must be UTC")
            if previous is not None and stamp <= previous:
                raise ValueError("timestamps must strictly increase")
            previous = stamp
            rows.append(
                (
                    "equipment",
                    stamp.astimezone(timezone.utc),
                    *(csv_number(row.get(role)) for role in ROLES),
                )
            )
        return rows


def evaluate(
    card: dict,
    rows: list[tuple] | source_profile.SourceRows,
    overrides: dict,
    engine="duckdb",
    dsn=None,
    *,
    screening_binding=None,
) -> dict:
    if source_screening.matches(card):
        return source_screening.evaluate(
            card, rows, overrides, engine, dsn, ROOT, screening_binding
        )
    if source_profile.is_source(card):
        if card["implementations"]["sql"]["status"] == "not_implemented":
            raise NotImplementedError("not_implemented: Source SQL capability is unavailable")
        return source_profile.evaluate(card, rows, overrides, engine, dsn, ROOT)
    if (
        card["id"] not in RULES
        or card["implementations"]["sql"]["status"] == "not_implemented"
        or "profile" in card["pipeline"]
    ):
        raise NotImplementedError(f"not_implemented: no native SQL kernel for {card['id']}")
    assert isinstance(rows, list)
    if card["id"] in independent.RULES:
        return independent.evaluate(card, rows, overrides, engine, dsn)
    definitions = {item["name"]: item for item in card["parameters"]}
    parameters = {name: item["default"] for name, item in definitions.items()}
    for name, value in overrides.items():
        if name not in definitions:
            raise ValueError(f"unknown parameter: {name}")
        if isinstance(value, bool) or finite(value) is None:
            raise ValueError(f"invalid parameter: {name}")
        if not definitions[name]["min"] <= value <= definitions[name]["max"]:
            raise ValueError(f"parameter out of range: {name}")
        parameters[name] = value
    # DB-API implementations have incompatible nominal cursor types.
    cursor: Any
    connection: Any
    if engine == "postgres":
        if not dsn:
            raise ValueError("PostgreSQL DSN required")
        import psycopg

        connection = psycopg.connect(dsn)
        connection.execute("SET client_encoding TO 'UTF8'")
        cursor = cast(Any, connection.cursor())
        placeholder = "%s"
    else:
        connection = duckdb.connect()
        cursor = cast(Any, connection.cursor())
        placeholder = "?"
    try:
        cursor.execute(
            "CREATE TEMP TABLE history (equipment_id VARCHAR, "
            "timestamp_utc TIMESTAMP WITH TIME ZONE, "
            + ", ".join(f'"{role}" DOUBLE PRECISION' for role in ROLES)
            + ")"
        )
        cursor.execute(
            "CREATE TEMP TABLE params ("
            + ", ".join(f'"{name}" DOUBLE PRECISION' for name in PARAMETERS)
            + ")"
        )
        if rows:
            cursor.executemany(
                "INSERT INTO history VALUES (" + ",".join([placeholder] * (len(ROLES) + 2)) + ")",
                rows,
            )
        cursor.execute(
            "INSERT INTO params VALUES (" + ",".join([placeholder] * len(PARAMETERS)) + ")",
            [parameters.get(name, 0) for name in PARAMETERS],
        )
        # These fresh temporary tables have no planner statistics. In PostgreSQL, default
        # cardinalities can inflate tiny-vector plans above JIT compilation thresholds.
        # Gather real statistics on both engines; keep their normal optimizer/JIT settings.
        cursor.execute("ANALYZE history")
        cursor.execute("ANALYZE params")
        stem = SQL / "rules" / RULES[card["id"]]
        files = [
            stem.with_suffix(".inputs.sql"),
            SQL / "lib/timebase.sql",
            SQL / "lib/history.sql",
            stem.with_suffix(".sql"),
            SQL / "lib/confirmation.sql",
            SQL / "lib/summary.sql",
        ]
        for path in files:
            cursor.execute(path.read_text())
        cursor.execute("SELECT raw, confirmed FROM series ORDER BY sample_index")
        series = cursor.fetchall()
        cursor.execute(
            'SELECT status, reason, "faultSeconds", "coveredSeconds", "activeSeconds" FROM summary'
        )
        summary = cursor.fetchone()
        if summary is None:
            raise RuntimeError("SQL summary returned no row")
        return {
            "raw": [row[0] for row in series],
            "confirmed": [row[1] for row in series],
            "summary": dict(
                zip(
                    ["status", "reason", "faultSeconds", "coveredSeconds", "activeSeconds"], summary
                )
            ),
        }
    finally:
        connection.close()


def compare(actual: dict, expected: dict, tolerance: float) -> list[str]:
    errors = []
    for field in ("raw", "confirmed"):
        if actual[field] != expected[field]:
            errors.append(f"{field}: expected {expected[field]}, got {actual[field]}")
    for field, value in expected["summary"].items():
        observed = actual["summary"][field]
        equal = observed == value
        if "profileId" not in expected and field.endswith("Seconds"):
            equal = abs(float(observed) - value) <= tolerance
        if not equal:
            errors.append(f"{field}: expected {value}, got {observed}")
    for key in ("profileId", "sourceSummary"):
        if key in expected and actual.get(key) != expected[key]:
            errors.append(f"{key}: expected {expected[key]!r}, got {actual.get(key)!r}")
    return errors


def catalog_cards():
    cards = [json.loads(path.read_text()) for path in sorted((ROOT / "rules").rglob("card.yaml"))]
    if len({card["id"] for card in cards}) != len(cards):
        raise ValueError("Duplicate catalog card id")
    return cards


def describe(rule_id):
    for card in catalog_cards():
        if card["id"] == rule_id:
            return card
    raise KeyError("Unknown rule: " + rule_id)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rules", default="*")
    parser.add_argument("--out", type=Path)
    metadata = parser.add_mutually_exclusive_group()
    metadata.add_argument("--list", action="store_true")
    metadata.add_argument("--describe", metavar="RULE_ID")
    parser.add_argument("--engine", choices=["duckdb", "postgres"], default="duckdb")
    parser.add_argument("--dsn", default=os.environ.get("OBA_POSTGRES_DSN"))
    parser.add_argument("--apar-python", default=os.environ.get("OBA_APAR_SQL_PYTHON"))
    parser.add_argument("--vpacc-python", default=os.environ.get("OBA_VPACC_SQL_PYTHON"))
    parser.add_argument("--aircx-python", default=os.environ.get("OBA_AIRCX_SQL_PYTHON"))
    args = parser.parse_args()
    if args.list or args.describe:
        print(json.dumps(catalog_cards() if args.list else describe(args.describe), indent=2))
        return 0
    if args.out is None:
        parser.error("--out is required for conformance")
        return 2
    selected = [card for card in catalog_cards() if fnmatch.fnmatchcase(card["id"], args.rules)]
    if args.rules.startswith("apar.") and not selected:
        print("not_implemented: unknown APAR selector", file=sys.stderr)
        return 2
    if args.rules.startswith("vpacc.") and not selected:
        print("not_implemented: unknown VPACC selector", file=sys.stderr)
        return 2
    if args.rules.startswith("aircx.") and not selected:
        print("not_implemented: unknown AIRCx selector", file=sys.stderr)
        return 2
    apar_cards = [card for card in selected if apar.matches(card)]
    apar_installed = None
    if apar_cards:
        try:
            phase = apar.validate_batch(ROOT)
            if phase == "default" and len(apar_cards) == len(selected):
                print("not_implemented: selected APAR SQL is unavailable", file=sys.stderr)
                return 2
            if phase == "positive":
                if args.out.exists() or Path(str(args.out) + ".apar-first.jsonl").exists():
                    raise FileExistsError("Refuse an existing APAR result or first-body sidecar")
                apar_installed = apar.Installed(ROOT, args.apar_python, args.engine, args.dsn)
        except (OSError, ValueError, KeyError, TypeError) as error:
            print(f"not_implemented: APAR installed/source gate refused: {error}", file=sys.stderr)
            return 2
    try:
        vpacc_installed = vpacc.prepare(ROOT, selected, args)
        aircx_installed = aircx.prepare(ROOT, selected, args)
    except (OSError, ValueError, KeyError, TypeError, NotImplementedError) as error:
        print(f"not_implemented: Installed native/source gate refused: {error}", file=sys.stderr)
        return 2
    if apar_installed is None and vpacc_installed is None and aircx_installed is None:
        args.out.unlink(missing_ok=True)
    screening = [card for card in selected if source_screening.matches(card)]
    if screening and len(screening) == len(selected):
        try:
            for card in screening:
                source_screening.validate(card, args.engine)
        except source_screening.ScreeningSQLError as error:
            print(f"{error.code}: {error}", file=sys.stderr)
            return 2
    else:
        # Mixed selections check fixed-six metadata before opening a DSN.
        for card in screening:
            cap = card.get("implementations", {}).get("sql", {})
            if type(cap.get("status")) is str and cap["status"] in {"implemented", "verified"}:
                source_screening.validate(card)
    if args.engine == "postgres" and not args.dsn:
        parser.error("PostgreSQL requires --dsn or OBA_POSTGRES_DSN")
    runtime_version = f"DuckDB {duckdb.__version__}"
    if args.engine == "postgres":
        import psycopg

        with psycopg.connect(args.dsn) as database:
            version = database.info.server_version
            runtime_version = f"PostgreSQL {version // 10000}.{version % 10000}"
    results = []
    unsupported_source = []
    apar_stream = None
    vpacc_stream = vpacc.open_stream(vpacc_installed, args.out)
    aircx_stream = aircx.open_stream(aircx_installed, args.out)
    stop_apar = False
    if apar_installed is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        apar_stream = Path(str(args.out) + ".apar-first.jsonl").open("x")
        apar_stream.write(json.dumps({"installedArtifact": apar_installed.evidence}) + "\n")
        apar_stream.flush()
    for path in sorted((ROOT / "rules").rglob("card.yaml")):
        card = json.loads(path.read_text())
        if (
            not fnmatch.fnmatchcase(card["id"], args.rules)
            or card["implementations"]["sql"]["status"] == "not_implemented"
        ):
            continue
        if source_screening.matches(card) and args.engine == "duckdb":
            source_screening.validate(card)
            unsupported_source.append(card["id"])
            continue
        if source_profile.is_source(card) and args.engine == "duckdb":
            source_profile.validate(card)  # Invalid or unknown claims must not be silently skipped.
            unsupported_source.append(card["id"])
            continue
        for case_path in sorted(path.parent.glob("vectors/*/case.json")):
            case = json.loads(case_path.read_text())
            expected_raw = (case_path.parent / "expected.json").read_bytes()
            expected = (
                json.loads(expected_raw, parse_int=float)
                if apar.matches(card)
                else json.loads(expected_raw)
            )
            try:
                if (
                    card["id"] not in RULES
                    and not apar.matches(card)
                    and not vpacc.matches(card)
                    and not aircx.matches(card)
                    and not source_profile.is_source(card)
                    and not source_screening.matches(card)
                ):
                    raise NotImplementedError(
                        "not_implemented: claimed SQL capability lacks a native kernel"
                    )
                if aircx.matches(card):
                    if aircx_installed is None or aircx_stream is None:
                        raise NotImplementedError("not_implemented: missing AIRCx artifact")
                    errors = aircx_installed.evaluate(card, case, case_path, aircx_stream)
                    results.append(
                        aircx.result(
                            aircx_installed, card, case, errors, args.engine, runtime_version
                        )
                    )
                    if errors:
                        stop_apar = True
                        break
                    continue
                if vpacc.matches(card):
                    if vpacc_installed is None or vpacc_stream is None:
                        raise NotImplementedError("not_implemented: missing VPACC artifact")
                    actual = vpacc_installed.evaluate(card, case, case_path, vpacc_stream)
                    errors = vpacc.compare(actual, vpacc_installed.expected(case_path))
                    results.append(
                        vpacc.result(
                            vpacc_installed, card, case, errors, args.engine, runtime_version
                        )
                    )
                    if errors:
                        stop_apar = True
                        break
                    continue
                if apar.matches(card):
                    if apar_installed is None or apar_stream is None:
                        raise NotImplementedError(
                            "not_implemented: missing installed APAR artifact"
                        )
                    actual = apar_installed.evaluate(card, case, case_path, apar_stream)
                    errors = apar.compare(actual, expected)
                    results.append(
                        {
                            "ruleId": card["id"],
                            "caseId": case["id"],
                            "level": 2,
                            "pass": not errors,
                            "differences": errors,
                            "implementationVersion": "0.1.0",
                            "runtimeVersion": (
                                "DuckDB "
                                + apar_installed.evidence["runtimeDistributions"]["duckdb"]
                                if args.engine == "duckdb"
                                else runtime_version
                            ),
                        }
                    )
                    if errors:
                        stop_apar = True
                        break
                    continue
                rows = load_rows(case_path.parent / "input.csv", card)
                parameters = dict(case.get("params", {}))
                if (source_profile.is_source(card) or source_screening.matches(card)) and case.get(
                    "pollSeconds"
                ) is not None:
                    parameters["pollSeconds"] = case["pollSeconds"]
                if source_screening.matches(card):
                    actual = evaluate(
                        card,
                        rows,
                        parameters,
                        args.engine,
                        args.dsn,
                        screening_binding=case.get("screeningBinding"),
                    )
                    errors = source_screening.compare(actual, expected)
                else:
                    actual = evaluate(card, rows, parameters, args.engine, args.dsn)
                    errors = compare(actual, expected, case["tolerance"]["absoluteSeconds"])
            except Exception as error:
                errors = [f"{type(error).__name__}: {error}"]
            results.append(
                {
                    "ruleId": card["id"],
                    "caseId": case["id"],
                    "level": 2,
                    "pass": not errors,
                    "differences": errors,
                    "implementationVersion": source_screening.implementation_version()
                    if source_screening.matches(card)
                    else "0.1.0",
                    "runtimeVersion": runtime_version,
                }
            )
            if (apar.matches(card) or vpacc.matches(card) or aircx.matches(card)) and errors:
                stop_apar = True
                break
        if stop_apar:
            break
    if apar_stream is not None:
        apar_stream.close()
    if vpacc_stream is not None:
        vpacc_stream.close()
    if aircx_stream is not None:
        aircx_stream.close()
    if not results:
        print(
            "unsupported_engine: selected Source profiles require PostgreSQL 17"
            if unsupported_source
            else "not_implemented: selector has no native SQL capability",
            file=sys.stderr,
        )
        return 2
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(
        json.dumps(
            {
                "language": "sql",
                "engine": args.engine,
                "corpusDigest": corpus_digest(ROOT, "sql"),
                "results": results,
            },
            indent=2,
        )
        + "\n"
    )
    failed = [result for result in results if not result["pass"]]
    for result in failed:
        print(f"{result['ruleId']} / {result['caseId']}: {result['differences']}")
    print(f"SQL ({args.engine}): {len(results) - len(failed)}/{len(results)} passed")
    return bool(failed) or not results


if __name__ == "__main__":
    sys.exit(main())
