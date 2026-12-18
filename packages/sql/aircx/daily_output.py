"""Local-date record nesting; calendar/count/arithmetic facts come from SQL."""

from . import serialization as wire


def _rows(connection, backend, table, *, unoccupied=False):
    extra = (
        ",last_tick-first_tick AS span_micros,observed_count AS sample_count,"
        "CAST(eligible_count AS DOUBLE PRECISION) AS eligible_number,"
        "CAST(target_count AS DOUBLE PRECISION) AS target_number,"
        "DATE '1970-01-01'+CAST(local_day_number AS INTEGER) AS local_date"
    )
    if unoccupied:
        extra += (
            ",CAST(unoccupied_count AS DOUBLE PRECISION) AS unoccupied_number,"
            "CAST(on_count AS DOUBLE PRECISION) AS on_number,final_reason AS verdict_reason"
        )
    return wire.rows(connection, backend, table, extra=extra, order=" ORDER BY day_ordinal")


def ranges(connection, backend, spec, binding):
    result = []
    for value in _rows(connection, backend, "aircx_daily_results"):
        value["collector_id"] = spec["collectorIds"][0]
        record = wire.record(value, "local-date")
        record["calendar"] = wire.calendar(value, binding["reportingTimezone"])
        unit = spec["sourceUnitMetrics"]["targetRange"]
        record["metrics"] = {
            "targetRange": wire.available(value["attempted_range"], unit)
            if value["metric_reason"] is None
            else wire.unavailable(unit, value["metric_reason"]),
            "parentEligibleCount": wire.available(value["eligible_number"], "count"),
            "targetEligibleCount": wire.available(value["target_number"], "count"),
        }
        record["components"] = [
            wire.component(
                spec["namedComponentOrder"][0],
                value["truth"],
                value["verdict_reason"],
                skipped=value["reason"] is not None,
            )
        ]
        result.append(record)
    return result


def unoccupied(connection, backend, spec, binding):
    hours = {}
    for row in wire.rows(connection, backend, "aircx_hourly_results", order=" ORDER BY hour_tick"):
        hours.setdefault(row["day_ordinal"], []).append(
            {
                "hourStartMicros": str(row["hour_tick"]),
                "localHourWithOffset": row["hour_label"],
                "unoccupiedSampleCount": row["sample_count"],
                "onCount": row["on_count"],
                "runPercent": wire.available(row["percentage"], "%")
                if row["percentage"] is not None
                else wire.unavailable("%", "unobserved"),
            }
        )
    result = []
    for value in _rows(connection, backend, "aircx_unoccupied_verdicts", unoccupied=True):
        value["collector_id"] = spec["collectorIds"][0]
        record = wire.record(value, "local-date")
        record["calendar"] = wire.calendar(value, binding["reportingTimezone"])
        if value["final_reason"] == "no_unoccupied_data":
            record["calendar"]["qualityIssues"].append("no_unoccupied_data")
        record["metrics"] = {
            "unoccupiedRunPercent": wire.available(value["percentage"], "%")
            if value["percentage"] is not None
            else wire.unavailable(
                "%", value["reason"] or "unobserved", skipped=value["reason"] is not None
            ),
            "unoccupiedSampleCount": wire.available(value["unoccupied_number"], "count"),
            "unoccupiedOnCount": wire.available(value["on_number"], "count"),
            "parentEligibleCount": wire.available(value["eligible_number"], "count"),
        }
        reason = value["companion_reason"]
        pressure = (
            wire.available(value["pressure"], "inH2O")
            if value["pressure"] is not None
            else (
                wire.unavailable("inH2O", "unobserved")
                if reason == "no_unoccupied_data"
                else wire.unavailable(
                    "inH2O",
                    reason or "short_circuit",
                    skipped=value["companion_state"] == "not_evaluated",
                )
            )
        )
        record["companions"] = [
            {
                "id": "unoccupiedPressureInconsistency",
                "state": value["companion_state"],
                "reason": reason,
                "metrics": {"meanUnoccupiedPressure": pressure},
            }
        ]
        record["components"] = [
            wire.component(
                "runFractionAbove",
                value["truth"],
                value["final_reason"],
                skipped=value["final_reason"] is not None,
            )
        ]
        record["hourlyObservations"] = hours.get(value["day_ordinal"], [])
        result.append(record)
    return result
