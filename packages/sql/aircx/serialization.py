"""Nesting and scalar wire spelling only; every scientific fact is native SQL."""

from typing import Any

from . import engine


def rows(connection, backend, table, *, extra="", order=""):
    return engine.fetch(connection, backend, "SELECT *" + extra + " FROM " + table + order)


def available(value, unit):
    return {"state": "available", "value": value, "wireHex": value.hex(), "unit": unit}


def unavailable(unit, reason, skipped=False):
    return {"state": "not_evaluated" if skipped else "unavailable", "reason": reason, "unit": unit}


def metric(value, unit):
    if value["reason"] is not None:
        return unavailable(unit, value["reason"])
    return available(value["value"], unit)


def component(name, truth, reason=None, skipped=False):
    state = (
        ("known_true" if truth else "known_false")
        if truth is not None
        else ("not_evaluated" if skipped else "unavailable")
    )
    return {"id": name, "state": state, "reason": reason if truth is None else None}


def bounds(value):
    if value["first_tick"] is None:
        return None
    return {
        "firstSampleMicros": str(value["first_tick"]),
        "lastSampleMicros": str(value["last_tick"]),
        "sampleCount": value["sample_count"],
        "spanMicroseconds": str(value["span_micros"]),
    }


def record(value, kind="window") -> dict[str, Any]:
    return {
        "collectorId": value["collector_id"],
        "kind": kind,
        "bounds": bounds(value),
        "emittedAtMicros": str(value["emitted_tick"]),
        "status": value["status"],
        "reason": value["verdict_reason"],
        "calendar": None,
        "metrics": {},
        "components": [],
        "companions": [],
        "hourlyObservations": [],
    }


def flags(value, pending=False):
    return [
        name
        for name in (
            "data_gap",
            "incomplete_day",
            "missing_evidence",
            "no_eligible_data",
            "insufficient_count",
        )
        if (pending and name == "incomplete_day")
        or (value[name] and (not pending or name not in ("no_eligible_data", "insufficient_count")))
    ]


def calendar(value, timezone, *, pending=False) -> dict[str, Any]:
    return {
        "localDate": str(value["local_date"]),
        "timezone": timezone,
        "startMidnightMicros": str(value["start_midnight"]),
        "endMidnightMicros": str(value["end_midnight"]),
        "qualityIssues": flags(value, pending),
    }
