"""Source-only original PG observation harness; never imports a native evaluator.

Run with an isolated copy of the pinned upstream tree and a task-owned database.
Outputs use exclusive creation: first observations cannot be overwritten.
"""

import argparse
import hashlib
import importlib.util
import json
import math
import re
from decimal import Decimal
from pathlib import Path

import psycopg
from psycopg import sql


def digest(data):
    return hashlib.sha256(data).hexdigest()


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as stream:
        json.dump(data, stream, indent=2, default=str, allow_nan=False)
        stream.write("\n")


def finite_json(value):
    if isinstance(value, float) and not math.isfinite(value):
        return str(value)
    if isinstance(value, dict):
        return {key: finite_json(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [finite_json(item) for item in value]
    return value


def query(cursor, statement, params=None):
    try:
        cursor.execute(statement, params)
        return {
            "columns": [c.name for c in cursor.description],
            "typeOids": [c.type_code for c in cursor.description],
            "rows": cursor.fetchall(),
        }
    except psycopg.Error as error:
        return {
            "exceptionClass": type(error).__name__,
            "sqlstate": error.sqlstate,
            "message": str(error),
            "primaryMessage": error.diag.message_primary,
        }


def instrumentation(rendered, rule):
    """Retain every original CTE; replace only the outer summary projection."""
    prefix = rendered.rsplit("\nSELECT\n", 1)[0]
    physical = "CASE WHEN {d} IS NULL OR {d} <= 0.0 OR {d} > (1 * 3600.0) THEN 0.0 ELSE {d} END"
    if rule == "SHORT-CYCLE":
        projection = (
            "SELECT f.timestamp_utc, f.confirmed AS raw, f.confirmed, "
            + physical.format(d="hd.dt_seconds")
            + " AS physical_held, f.held_seconds AS counted "
            "FROM final f JOIN held hd USING (equipment_id,timestamp_utc) "
            "ORDER BY f.timestamp_utc"
        )
    elif rule == "SCHED-247":
        projection = (
            "SELECT r.timestamp_utc, r.raw_fault AS raw, f.confirmed, "
            + physical.format(d="h.dt_seconds")
            + " AS physical_held, f.held_seconds AS counted "
            "FROM ranked r JOIN final f USING (equipment_id,timestamp_utc) "
            "JOIN held h USING (equipment_id,timestamp_utc) ORDER BY r.timestamp_utc"
        )
    else:
        # Copy the rendered original final confirmation expression byte-for-byte.
        match = re.search(
            r"CASE WHEN raw_fault = 1 AND streak_elapsed >= [^\n]+ END AS confirmed",
            rendered,
        )
        assert match is not None
        confirm = match[0]
        counted = (
            "CASE WHEN assessed = 1 THEN held_seconds ELSE 0.0 END"
            if rule == "SCHED-MOTOR-OFFHRS"
            else "held_seconds"
        )
        projection = (
            "SELECT timestamp_utc, raw_fault AS raw, "
            + confirm
            + ", held_seconds AS physical_held, "
            + counted
            + " AS counted FROM ranked ORDER BY timestamp_utc"
        )
    return prefix + "\n" + projection + ";\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--packet", type=Path, required=True)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--dsn", required=True)
    args = parser.parse_args()
    expanded = args.packet / "expanded-freeze"
    renderer_path = args.source / "sql/fdd/render_rule.py"
    spec = importlib.util.spec_from_file_location("isolated_pinned_renderer", renderer_path)
    assert spec is not None and spec.loader is not None
    renderer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(renderer)
    connection = psycopg.connect(args.dsn, autocommit=True)
    cursor = connection.cursor()
    cursor.execute("SET client_encoding = 'UTF8'")
    cursor.execute("SET TIME ZONE 'UTC'")
    cursor.execute("SET extra_float_digits = 3")
    save(
        args.output / "server.json",
        query(
            cursor,
            "SELECT version(), current_database(), "
            "current_user, current_setting('server_version_num'), current_setting('TimeZone')",
        ),
    )
    assert connection.info.server_version == 170012
    helpers = args.source / "sql/fdd/postgres/postgres_helpers.sql"
    cursor.execute(helpers.read_text())
    save(
        args.output / "helper.json",
        {
            "fileSha256": digest(helpers.read_bytes()),
            "installed": query(
                cursor, "SELECT pg_get_functiondef('fdd.try_double(text)'::regprocedure)"
            ),
        },
    )
    successes, refused = [], []
    for index in sorted((expanded / "index").glob("*.json")):
        for member in json.loads(index.read_text())["members"]:
            if member["outcome"] != "success":
                refused.append(
                    {
                        "id": member["id"],
                        "executedSql": False,
                        "inputSha256": digest((expanded / member["input"]).read_bytes()),
                    }
                )
                continue
            request_bytes = (expanded / member["input"]).read_bytes()
            request = json.loads(request_bytes, parse_float=Decimal)
            slug = member["id"].split("/")[0]
            metadata = json.loads((args.packet / "parameters" / (slug + ".json")).read_text())
            roles = sorted(set(metadata["actualSqlRoles"]) | set(metadata["declaredRoles"]))
            cursor.execute("DROP TABLE IF EXISTS pg_temp.history")
            definitions = [sql.SQL("equipment_id text"), sql.SQL("timestamp_utc timestamptz")]
            definitions += [
                sql.SQL("{} {}").format(
                    sql.Identifier(role),
                    sql.SQL("text" if role == "occupancy_status" else "double precision"),
                )
                for role in roles
            ]
            cursor.execute(
                sql.SQL("CREATE TEMP TABLE history ({})").format(sql.SQL(",").join(definitions))
            )
            rows = []
            for position, timestamp in enumerate(request["timestampsUtc"]):
                row = [request["equipment"]["id"], timestamp]
                for role in roles:
                    value = request["columns"].get(role, [None] * len(request["timestampsUtc"]))[
                        position
                    ]
                    # Explicit text parameter -> source role type, preserving JSON decimal digits.
                    row.append(
                        None if value is None else (value if isinstance(value, str) else str(value))
                    )
                rows.append(row)
            placeholders = [sql.SQL("%s::text"), sql.SQL("%s::timestamptz")]
            placeholders += [
                sql.SQL("%s::text" if role == "occupancy_status" else "%s::double precision")
                for role in roles
            ]
            cursor.executemany(
                sql.SQL("INSERT INTO history VALUES ({})").format(sql.SQL(",").join(placeholders)),
                rows,
            )
            overrides = {key: float(value) for key, value in request["params"].items()}
            if "confirm_seconds" in overrides:
                overrides["confirm_min"] = overrides.pop("confirm_seconds") / 60
            rendered, values, _ = renderer._render(
                request["ruleId"], float(request["pollSeconds"]), overrides
            )
            original_path = args.source / "sql/fdd/postgres/rules" / metadata["tuning"]["sql_file"]
            original = original_path.read_bytes()
            literals = {
                key: renderer._format_value(values[key])
                for key in sorted(set(renderer._PLACEHOLDER.findall(original.decode())))
            }
            case = args.output / "cases" / member["id"]
            case.mkdir(parents=True, exist_ok=True)
            with (case / "original-rendered.sql").open("x") as stream:
                stream.write(rendered)
            save(
                case / "binding.json",
                {
                    "inputSha256": digest(request_bytes),
                    "templateSha256": digest(original),
                    "rendererSha256": digest(renderer_path.read_bytes()),
                    "renderedSha256": digest(rendered.encode()),
                    "literals": literals,
                    "historyTypes": {
                        "equipment_id": "text",
                        "timestamp_utc": "timestamptz",
                        **{r: "text" if r == "occupancy_status" else "float8" for r in roles},
                    },
                    "transportRows": rows,
                },
            )
            # First actual original SELECT is retained before instrumentation or adjudication.
            save(case / "first-original.json", query(cursor, rendered))
            trace_sql = instrumentation(rendered, request["ruleId"])
            with (case / "trace-projection.sql").open("x") as stream:
                stream.write(trace_sql)
            save(case / "first-trace.json", query(cursor, trace_sql))
            prefix = rendered.rsplit("\nSELECT\n", 1)[0]
            cte = "cycles" if request["ruleId"] == "SHORT-CYCLE" else "ranked"
            save(
                case / "operand-types.json",
                query(
                    cursor,
                    prefix
                    + "\nSELECT jsonb_object_agg(a.attname, format_type(a.atttypid, a.atttypmod)) "
                    "FROM pg_attribute a WHERE a.attrelid = 'pg_temp.history'::regclass AND a.attnum > 0",
                ),
            )
            # Full row JSON discloses source intermediates without changing their expressions.
            save(
                case / "first-intermediates.json",
                query(
                    cursor,
                    prefix + "\nSELECT row_to_json(t) FROM " + cte + " t ORDER BY timestamp_utc",
                ),
            )
            type_fields = (
                ("u", "held_s", "epoch_s")
                if cte == "cycles"
                else ("held_seconds", "streak_elapsed", "raw_fault")
            )
            save(
                case / "cte-operand-types.json",
                query(
                    cursor,
                    prefix
                    + "\nSELECT "
                    + ", ".join("pg_typeof(" + name + ") AS " + name for name in type_fields)
                    + " FROM "
                    + cte
                    + " LIMIT 1",
                ),
            )
            successes.append(member["id"])
    save(args.output / "adapter-refusals-not-executed.json", refused)
    save(
        args.output / "execution-index.json",
        {"successesExecuted": successes, "adapterRefusalsNotExecuted": len(refused)},
    )
    probes = {
        "float8-out-of-range": "SELECT '1e309'::double precision",
        "float8-invalid-text": "SELECT 'not-a-number'::double precision",
        "float8-overflow": "SELECT '1e308'::float8 * '1e308'::float8",
        "numeric-overflow": "SELECT power(10::numeric, 131072::numeric)",
        "numeric-to-float8-overflow": "SELECT (1e309::numeric)::float8",
        "nan-infinity": "SELECT 'NaN'::float8 <= .05, 'NaN'::float8 > .05, "
        "'Infinity'::float8 <= .05, '-Infinity'::float8 <= .05, "
        "fdd.try_double('NaN'), fdd.try_double('1e99999'), fdd.try_double('not-a-number')",
        "operand-types": "SELECT pg_typeof(20.5555556), pg_typeof(1e-9), pg_typeof(3599.999), "
        "pg_typeof(EXTRACT(EPOCH FROM '2026-01-01Z'::timestamptz)), "
        "pg_typeof('1'::float8 * 300::numeric), pg_typeof(100.0 * .5 - 1e-9)",
    }
    cursor.execute("DROP TABLE pg_temp.history")
    cursor.execute(
        "CREATE TEMP TABLE history (equipment_id text, timestamp_utc timestamptz, occupancy_status text)"
    )
    cursor.execute("INSERT INTO history VALUES ('probe-A','2026-01-01T00:00:00Z','0')")
    probes["missing-fixed-history-column"] = renderer.render("SCHED-1")
    for name, statement in probes.items():
        # Nonfinite returns are serialized as their PostgreSQL textual representation.
        result = finite_json(query(cursor, statement))
        save(args.output / "probes" / (name + ".json"), {"sql": statement, "observation": result})
    connection.close()


if __name__ == "__main__":
    main()
