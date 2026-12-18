"""Additional platform probes and unchanged-query plans, after first-output freeze."""

import argparse
import json
from pathlib import Path

import psycopg
from psycopg import sql

from observe import finite_json, query, save


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--observations", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--dsn", required=True)
    args = parser.parse_args()
    connection = psycopg.connect(args.dsn, autocommit=True)
    cursor = connection.cursor()
    cursor.execute("SET client_encoding = 'UTF8'")
    cursor.execute("SET TIME ZONE 'UTC'")
    for slug in ("sched-1", "sched-247", "sched-motor-offhrs", "short-cycle"):
        case = next(
            path
            for path in sorted((args.observations / "cases" / slug).iterdir())
            if json.loads((path / "cte-operand-types.json").read_text()).get("rows")
        )
        binding = json.loads((case / "binding.json").read_text())
        types = binding["historyTypes"]
        cursor.execute("DROP TABLE IF EXISTS pg_temp.history")
        cursor.execute(
            sql.SQL("CREATE TEMP TABLE history ({})").format(
                sql.SQL(",").join(
                    sql.SQL("{} {}").format(sql.Identifier(name), sql.SQL(kind))
                    for name, kind in types.items()
                )
            )
        )
        cursor.executemany(
            sql.SQL("INSERT INTO history VALUES ({})").format(
                sql.SQL(",").join(sql.SQL("%s::" + kind) for kind in types.values())
            ),
            binding["transportRows"],
        )
        original = (case / "original-rendered.sql").read_text()
        save(
            args.output / (slug + "-explain.json"),
            {
                "case": case.name,
                "renderedSha256": binding["renderedSha256"],
                "observation": query(cursor, "EXPLAIN (VERBOSE, FORMAT JSON) " + original),
            },
        )
    statements = {
        "numeric-nan": "SELECT 'NaN'::numeric <= .05, 'NaN'::numeric > .05, "
        "'NaN'::numeric = 'NaN'::numeric, ('NaN'::numeric)::text",
        "exact-source-intermediate-types": "SELECT pg_typeof('1'::float8 * 300::numeric), "
        "pg_typeof(sum(300::numeric)), pg_typeof(sum('1'::float8 * 300::numeric)), "
        "pg_typeof(sum(300::numeric) / 3600.0), "
        "pg_typeof(sum('1'::float8 * 300::numeric) / 3600.0)",
        "raw-role-insert-overflow": "INSERT INTO history (equipment_id, timestamp_utc, "
        "boiler_operating_status) VALUES ('probe-overflow', '2026-01-01Z', '1e309'::float8) RETURNING *",
        "raw-role-insert-invalid": "INSERT INTO history (equipment_id, timestamp_utc, "
        "boiler_operating_status) VALUES ('probe-invalid', '2026-01-01Z', 'not-a-number'::float8) RETURNING *",
    }
    for name, statement in statements.items():
        save(
            args.output / (name + ".json"),
            {"sql": statement, "observation": finite_json(query(cursor, statement))},
        )
    connection.close()


if __name__ == "__main__":
    main()
