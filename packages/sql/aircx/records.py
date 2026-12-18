"""Project qualified ordinary/sensor records without recomputing their evidence."""

from . import serialization as wire


def _values(connection, backend, table):
    return {(r["record_id"], r["metric_name"]): r for r in wire.rows(connection, backend, table)}


def _components(connection, backend, table):
    return {(r["record_id"], r["component_name"]): r for r in wire.rows(connection, backend, table)}


def _fill(record, value, units, names, metrics, components):
    key = value["record_id"]
    blocked = value["reason"]
    record["metrics"] = {
        name: wire.metric(metrics[(key, name)], unit)
        if (key, name) in metrics
        else wire.unavailable(unit, blocked or "short_circuit", skipped=True)
        for name, unit in units.items()
    }
    record["components"] = [
        wire.component(name, components[(key, name)]["truth"], "arithmetic_unavailable")
        if (key, name) in components
        else wire.component(name, None, blocked or "short_circuit", skipped=True)
        for name in names
    ]


def windows(connection, backend, spec):
    metrics = _values(connection, backend, "aircx_window_metrics")
    components = _components(connection, backend, "aircx_window_components")
    companions = {
        r["record_id"]: r for r in wire.rows(connection, backend, "aircx_tracking_results")
    }
    tracking = _values(connection, backend, "aircx_tracking_metrics")
    result = []
    for value in wire.rows(
        connection,
        backend,
        "aircx_window_results",
        extra=",last_tick-first_tick AS span_micros",
        order=" ORDER BY emitted_row",
    ):
        record = wire.record(value)
        _fill(
            record,
            value,
            spec["sourceUnitMetrics"],
            spec["namedComponentOrder"],
            metrics,
            components,
        )
        if value["record_id"] in companions:
            c = companions[value["record_id"]]
            projected = {
                "id": c["companion_id"],
                "state": c["state"],
                "reason": c["reason"],
                "metrics": {},
            }
            if c["initial_reason"] is None:
                unit = c["source_unit"]
                units = {
                    "meanAbsoluteTargetDifference": "°F difference" if unit == "°F" else unit,
                    "meanTarget": unit,
                    "trackingPercent": "%",
                }
                projected["metrics"] = {
                    name: wire.metric(tracking[(value["record_id"], name)], u)
                    if (value["record_id"], name) in tracking
                    else wire.unavailable(u, "arithmetic_unavailable")
                    for name, u in units.items()
                }
            record["companions"].append(projected)
        result.append(record)
    return result


def sensors(connection, backend, spec):
    metrics = _values(connection, backend, "aircx_sensor_metrics")
    components = _components(connection, backend, "aircx_sensor_components")
    result = []
    for value in wire.rows(
        connection,
        backend,
        "aircx_sensor_results",
        extra=",last_tick-first_tick AS span_micros",
        order=" ORDER BY record_id",
    ):
        if value["collector_id"] not in spec["collectorIds"]:
            continue
        record = wire.record(value)
        units, names = spec["sourceUnitMetrics"], spec["namedComponentOrder"]
        if value["test_id"] == "fullyOpen":
            units = {"meanAbsoluteOutdoorMixedDifference": "°F difference"}
            names = ["meanAbsoluteDifferenceAbove"]
        _fill(record, value, units, names, metrics, components)
        result.append(record)
    return result
