"""Typed relation transport for native independent SQL stages and handwritten rule kernels."""

import os
from pathlib import Path
from typing import Any, cast

import duckdb

from packages.sql.harness.classifier_config import finite

SQL = Path(__file__).resolve().parents[1]


def execute(plan, timestamps, columns, engine="duckdb", dsn=None):
    """Bind data/configuration; all arithmetic, normalization of future mode and events is SQL."""
    connection: Any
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

        def table(name, definition, rows):
            # Relation names and definitions are source literals; all caller data is bound.
            cursor.execute(f"CREATE TEMP TABLE {name} ({definition})")
            if rows:
                cursor.executemany(
                    f"INSERT INTO {name} VALUES (" + ",".join([placeholder] * len(rows[0])) + ")",
                    rows,
                )
            cursor.execute(f"ANALYZE {name}")

        table(
            "stage_config",
            "fan_source VARCHAR, fan_column VARCHAR, fan_threshold DOUBLE PRECISION, state_column VARCHAR, has_gate BOOLEAN, max_gap_seconds DOUBLE PRECISION, confirmation_seconds DOUBLE PRECISION, coverage_floor DOUBLE PRECISION",
            [plan["config"]],
        )
        table(
            "stage_control_config",
            "enabled BOOLEAN, holdoff_seconds DOUBLE PRECISION, mode_column VARCHAR, mode_delay_seconds DOUBLE PRECISION, test_started_at DOUBLE PRECISION, test_duration_seconds DOUBLE PRECISION",
            [plan.get("controls", (False, 0, None, 0, -1, 1))],
        )
        table(
            "stage_original_rows",
            "equipment_id VARCHAR, row_index INTEGER, t DOUBLE PRECISION",
            [("equipment", index, time) for index, time in enumerate(timestamps)],
        )
        table(
            "stage_original_observations",
            "row_index INTEGER, role VARCHAR, value DOUBLE PRECISION",
            [
                (index, role, finite(value))
                for role, values in columns.items()
                for index, value in enumerate(values)
            ],
        )
        table(
            "stage_windows",
            "role VARCHAR, window_seconds DOUBLE PRECISION",
            [(item["role"], item["seconds"]) for item in plan["windows"]],
        )
        table(
            "stage_required_roles", "role VARCHAR", [(role,) for role in sorted(plan["required"])]
        )
        table(
            "stage_allowed_states", "state INTEGER", [(state,) for state in plan["allowed"] or []]
        )
        table(
            "stage_rule_parameters",
            "name VARCHAR, value DOUBLE PRECISION",
            list(plan.get("parameters", {}).items()),
        )
        for path in (
            SQL / "stages/timers.sql",
            SQL / "stages/context.sql",
            SQL / "stages/measurements.sql",
            SQL / "stages/controls.sql",
            plan["kernel"],
            SQL / "stages/confirmation.sql",
            SQL / "stages/summary.sql",
        ):
            cursor.execute(path.read_text())
            # Share immutable native results across output queries instead of repeatedly
            # expanding the same view graph. No arithmetic moves into the adapter.
            views = {
                "timers.sql": ("stage_rows", "stage_observations"),
                "context.sql": ("stage_context",),
                "measurements.sql": ("stage_means",),
                "controls.sql": ("stage_evaluation",),
                "confirmation.sql": ("stage_series",),
            }.get(path.name, ())
            for view in views:
                cursor.execute(f"CREATE TEMP TABLE {view}_cache AS SELECT * FROM {view}")
                cursor.execute(f"CREATE OR REPLACE TEMP VIEW {view} AS SELECT * FROM {view}_cache")
                cursor.execute(f"ANALYZE {view}_cache")
        cursor.execute(
            "SELECT raw, confirmed FROM stage_series WHERE is_original ORDER BY row_index"
        )
        series = cursor.fetchall()
        cursor.execute(
            'SELECT status, reason, "activeSeconds", "coveredSeconds", "faultSeconds" FROM stage_summary'
        )
        summary = dict(
            zip(
                ("status", "reason", "activeSeconds", "coveredSeconds", "faultSeconds"),
                cursor.fetchone(),
            )
        )
        cursor.execute(
            "SELECT m.role, m.mean FROM stage_means m JOIN stage_rows r ON r.row_index = m.row_index WHERE r.is_original ORDER BY m.row_index, m.role"
        )
        diagnostics: dict[str, list] = {name: [] for name in plan["diagnostics"].values()}
        for role, value in cursor.fetchall():
            diagnostics[plan["diagnostics"][role]].append(value)
        if plan.get("controlDiagnostics"):
            cursor.execute(
                "SELECT mode_suppressed, test_mode_active FROM stage_evaluation WHERE is_original ORDER BY row_index"
            )
            controls = cursor.fetchall()
            diagnostics["modeSuppressed"] = [
                None if row[0] is None else float(row[0]) for row in controls
            ]
            diagnostics["testModeActive"] = [float(row[1]) for row in controls]
        extra = plan.get("kernelDiagnostics", {})
        if extra:
            # Column aliases are fixed handwritten kernel metadata, never card expressions.
            cursor.execute(
                "SELECT "
                + ",".join(extra.values())
                + " FROM stage_series WHERE is_original ORDER BY row_index"
            )
            extra_rows = cursor.fetchall()
            for index, name in enumerate(extra):
                diagnostics[name] = [row[index] for row in extra_rows]
        cursor.execute("SELECT t, raw, confirmed FROM stage_series ORDER BY row_index")
        timeline = cursor.fetchall()
        return {
            "raw": [row[0] for row in series],
            "confirmed": [row[1] for row in series],
            "summary": summary,
            "diagnostics": diagnostics,
            "timeline": {
                "timestamps": [row[0] for row in timeline],
                "raw": [row[1] for row in timeline],
                "confirmed": [row[2] for row in timeline],
            },
        }
    finally:
        connection.close()
