"""Fixed SQL collector orchestration; no caller evidence is interpreted in Python."""

from . import current

BANK_TABLES = ("aircx_bank_states", "aircx_bank_members", "aircx_bank_events", "aircx_bank_aborted")


def _bank(connection, label):
    current.stage(connection, "bank")
    for source, suffix in zip(BANK_TABLES, ("states", "members", "events", "aborted"), strict=True):
        connection.execute(
            "CREATE TEMP TABLE aircx_" + label + "_" + suffix + " AS SELECT * FROM " + source
        )
    for table in (*BANK_TABLES, "aircx_collection_rows", "aircx_collector_settings"):
        connection.execute("DROP TABLE " + table)


def mixing(connection):
    connection.execute(
        "CREATE TEMP TABLE aircx_collector_settings AS "
        "SELECT 'econ.sensor.mixing' AS collector_id,FALSE AS check_before_append,"
        "TRUE AS retain_short,TRUE AS has_max_span,'mixingWindowSeconds' AS window_parameter,"
        "'mixingMaximumSpanSeconds' AS maximum_parameter,p.wire_value AS minimum_samples "
        "FROM aircx_condition c JOIN aircx_parameter_wire p ON p.name='mixingMinimumSamples' "
        "WHERE c.group_id='economizer'"
    )
    connection.execute(
        "CREATE TEMP TABLE aircx_collection_rows AS SELECT p.row_ordinal,o.tick,"
        "p.parent_state='eligible' AND p.proof_state='on' AS eligible,o.gap,"
        "COALESCE(p.parent_reason,'proof_off') AS reason "
        "FROM aircx_current_parent p JOIN aircx_operating_current o USING(row_ordinal)"
    )
    _bank(connection, "mixing")


def opened(connection):
    connection.execute(
        "CREATE TEMP TABLE aircx_open_settings AS "
        "SELECT p.wire_value AS minimum_samples_exclusive "
        "FROM aircx_condition c JOIN aircx_parameter_wire p ON p.name='openMinimumSamplesExclusive' "
        "WHERE c.group_id='economizer'"
    )
    connection.execute(
        "CREATE TEMP TABLE aircx_open_rows AS SELECT p.row_ordinal,o.tick,o.gap,"
        "p.parent_state='eligible' AND p.proof_state='on' "
        "AND p.outdoor_damper_command > cutoff.wire_value AS allowed,"
        "CASE WHEN p.parent_state<>'eligible' OR p.proof_state<>'on' "
        "THEN COALESCE(p.parent_reason,'proof_off') ELSE 'leaf_not_applicable' END AS reason "
        "FROM aircx_current_parent p JOIN aircx_operating_current o USING(row_ordinal) "
        "LEFT JOIN aircx_parameter_wire cutoff ON cutoff.name='fullyOpenDamperThreshold'"
    )
    current.stage(connection, "open-bank")


def selected(connection):
    connection.execute(
        "CREATE TEMP TABLE aircx_collector_settings AS "
        "SELECT c.selected_collector AS collector_id,c.group_id='airside' AS check_before_append,"
        "c.group_id='economizer' AS retain_short,c.group_id='economizer' AS has_max_span,"
        "'analysisWindowSeconds' AS window_parameter,'maximumSpanSeconds' AS maximum_parameter,"
        "p.wire_value AS minimum_samples "
        "FROM aircx_condition c JOIN aircx_parameter_wire p ON p.name='minimumSamples' "
        "WHERE c.result_kind='window' AND c.condition_id<>'aircx.econ.temperature-sensor-inconsistency'"
    )
    connection.execute(
        "CREATE TEMP TABLE aircx_collection_rows AS SELECT g.row_ordinal,g.tick,g.gap,"
        "CASE WHEN c.group_id='economizer' THEN e.collection_state='collecting' "
        "ELSE g.collection_state='collecting' END AS eligible,"
        "CASE WHEN c.group_id='economizer' THEN e.collection_reason "
        "ELSE g.collection_reason END AS reason "
        "FROM aircx_regular_gate g CROSS JOIN aircx_condition c "
        "LEFT JOIN aircx_economizer_gate e USING(row_ordinal)"
    )
    _bank(connection, "selected")


def daily(connection):
    connection.execute(
        "CREATE TEMP TABLE aircx_daily_settings AS SELECT c.target_needed,"
        "EXISTS(SELECT 1 FROM aircx_roles r WHERE r.selected_target) AS target_bound "
        "FROM aircx_condition c WHERE c.result_kind='local-date'"
    )
    current.stage(connection, "daily")
