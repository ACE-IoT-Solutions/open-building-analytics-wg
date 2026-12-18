"""Fixed native stage orchestration; Python never reads a scientific branch result."""

from . import engine

COHORT_TABLES = (
    "aircx_scoped_members",
    "aircx_cohort_completeness",
    "aircx_member_first_operation",
    "aircx_converted_members",
    "aircx_cohort_scan",
    "aircx_cohort_results",
    "aircx_scope",
)


def stage(connection, name):
    connection.execute((engine.BASE / "stages" / (name + ".sql")).read_text())


def run(connection):
    connection.execute(
        "CREATE TEMP TABLE aircx_scope AS SELECT k.row_ordinal,r.cohort_id "
        "FROM aircx_clock_results k CROSS JOIN aircx_roles r WHERE r.is_proof"
    )
    stage(connection, "cohort")
    stage(connection, "status-proof")
    stage(connection, "current-proof")
    for table in COHORT_TABLES:
        connection.execute("DROP TABLE " + table)
    connection.execute(
        "CREATE TEMP TABLE aircx_scope AS SELECT p.row_ordinal,r.cohort_id "
        "FROM aircx_current_proof p CROSS JOIN aircx_roles r CROSS JOIN aircx_condition c "
        "WHERE r.full_parent AND p.proof_state <> 'unknown' "
        "AND (c.group_id = 'airside' OR p.proof_state = 'on')"
    )
    stage(connection, "cohort")
    stage(connection, "parent-sources")
    stage(connection, "current-parent")


def finish(connection):
    # Required member values are retained before the next scoped reduction reuses
    # its temporary work tables. This is a data copy, never an incremental mean.
    connection.execute(
        "CREATE TEMP TABLE aircx_required_converted AS SELECT * FROM aircx_converted_members"
    )
    stage(connection, "operating")
    for table in COHORT_TABLES:
        connection.execute("DROP TABLE " + table)
    connection.execute(
        "CREATE TEMP TABLE aircx_scope AS SELECT o.row_ordinal,r.cohort_id "
        "FROM aircx_operating_current o CROSS JOIN aircx_roles r "
        "WHERE r.leaf_only AND o.running"
    )
    stage(connection, "cohort")
    stage(connection, "leaf-current")
    for table in COHORT_TABLES:
        connection.execute("DROP TABLE " + table)
    connection.execute(
        "CREATE TEMP TABLE aircx_scope AS SELECT p.row_ordinal,r.cohort_id "
        "FROM aircx_current_parent p CROSS JOIN aircx_roles r "
        "CROSS JOIN aircx_condition c "
        "JOIN aircx_regular_gate g ON g.row_ordinal=p.row_ordinal "
        "WHERE r.selected_target AND ("
        "(c.result_kind='local-date' AND p.parent_state='eligible') OR "
        "(c.result_kind='window' AND g.collection_state='collecting'))"
    )
    stage(connection, "cohort")
    stage(connection, "target-current")
