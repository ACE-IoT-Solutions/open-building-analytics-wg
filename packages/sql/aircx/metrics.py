"""Fixed SQL lazy-reduction stages; no scientific value returns to the driver."""

from . import current, engine

MEAN_TABLES = (
    "aircx_metric_requests",
    "aircx_metric_terms",
    "aircx_metric_shape",
    "aircx_metric_scan",
    "aircx_metric_mean_results",
)


def sensors(connection):
    current.stage(connection, "sensor-plan")
    template = (engine.BASE / "stages/sensor-requests.sql").read_text()
    for phase in (1, 2, 3, 4):
        connection.execute(template.replace("__PHASE__", str(phase)))
        current.stage(connection, "metric-mean")
        connection.execute(
            "INSERT INTO aircx_sensor_metrics SELECT record_id,metric_name,mean_value,reason "
            "FROM aircx_metric_mean_results"
        )
        connection.execute(
            "INSERT INTO aircx_sensor_components "
            "SELECT q.record_id,q.phase,q.component_name, "
            "CASE WHEN m.reason IS NULL THEN m.mean_value>p.wire_value "
            "ELSE CAST(NULL AS BOOLEAN) END "
            "FROM aircx_sensor_requests q JOIN aircx_metric_mean_results m "
            "ON m.record_id=q.record_id AND m.metric_name=q.metric_name "
            "JOIN aircx_parameter_wire p ON p.name=q.parameter_name"
        )
        for table in (*MEAN_TABLES, "aircx_sensor_requests", "aircx_sensor_term_difference"):
            connection.execute("DROP TABLE " + table)
    current.stage(connection, "sensor-finish")
    current.stage(connection, "sensor-state")
    current.stage(connection, "economizer-gate")


def windows(connection, condition_id):
    current.stage(connection, "window-plan")
    template = (engine.BASE / "stages/window-requests.sql").read_text()
    for phase in (1, 2, 3):
        connection.execute(template.replace("__PHASE__", str(phase)))
        current.stage(connection, "metric-mean")
        current.stage(connection, "window-results")
        for table in (
            *MEAN_TABLES,
            "aircx_window_requests",
            "aircx_window_term_sources",
            "aircx_window_fraction",
            "aircx_window_sorted",
            "aircx_window_difference",
            "aircx_window_term_values",
            "aircx_window_attempts",
        ):
            connection.execute("DROP TABLE " + table)
    current.stage(connection, "window-components")
    if condition_id.endswith("target-reset") or condition_id in (
        "aircx.air.unoccupied-fan-operation",
        "aircx.econ.temperature-sensor-inconsistency",
    ):
        query = "SELECT record_id,CAST(NULL AS BOOLEAN) AS truth FROM aircx_window_records"
    else:
        query = (engine.BASE / "rules" / (condition_id[6:] + ".sql")).read_text()
    connection.execute("CREATE TEMP TABLE aircx_rule_truth AS " + query)
    current.stage(connection, "window-verdicts")


def tracking(connection):
    current.stage(connection, "tracking-plan")
    template = (engine.BASE / "stages/tracking-requests.sql").read_text()
    for phase in (1, 2):
        connection.execute(template.replace("__PHASE__", str(phase)))
        current.stage(connection, "metric-mean")
        connection.execute(
            "INSERT INTO aircx_tracking_metrics "
            "SELECT record_id,metric_name,mean_value,reason FROM aircx_metric_mean_results"
        )
        for table in (*MEAN_TABLES, "aircx_tracking_difference"):
            connection.execute("DROP TABLE " + table)
    current.stage(connection, "tracking-finish")


def daily(connection, condition_id):
    if condition_id == "aircx.air.unoccupied-fan-operation":
        current.stage(connection, "unoccupied")
        current.stage(connection, "hourly")
        current.stage(connection, "metric-mean")
        connection.execute(
            "CREATE TEMP TABLE aircx_unoccupied_pressure AS SELECT * FROM aircx_metric_mean_results"
        )
        for table in MEAN_TABLES:
            connection.execute("DROP TABLE " + table)
        current.stage(connection, "unoccupied-verdicts")
    else:
        current.stage(connection, "daily-results")
        query = (engine.BASE / "rules" / (condition_id[6:] + ".sql")).read_text()
        connection.execute("CREATE TEMP TABLE aircx_daily_truth AS " + query)
        current.stage(connection, "daily-verdicts")
