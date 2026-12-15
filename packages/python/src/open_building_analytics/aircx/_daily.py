"""Observed local-date custody, quality gates, target ranges and schedule screening."""

from datetime import date
from typing import Any

from ._clock import day_bounds, tick_of
from ._numbers import (
    ArithmeticUnavailable,
    available,
    component,
    divide,
    mean,
    multiply,
    subtract,
    unavailable,
)
from ._results import blank_record, bounds

QUALITY_ORDER = [
    "data_gap",
    "incomplete_day",
    "missing_evidence",
    "no_eligible_data",
    "insufficient_count",
]


def occupied(local, schedule):
    key = local.date().isoformat()
    intervals = schedule["dateExceptions"].get(key, schedule["weekly"][str(local.isoweekday())])
    minute = local.hour * 60 + local.minute
    return any(interval["startMinute"] <= minute < interval["endMinute"] for interval in intervals)


class Daily:
    def __init__(self, condition, spec, binding, p, zone):
        self.condition, self.spec, self.binding, self.p, self.zone = (
            condition,
            spec,
            binding,
            p,
            zone,
        )
        self.rows, self.accepted, self.targets = [], [], []
        self.quality = set()
        self.day: date | None = None
        self.start: int | None = None
        self.end: int | None = None
        self.unoccupied = condition.endswith("unoccupied-fan-operation")
        self.hours = {}

    def calendar(self, quality=None):
        assert self.day is not None
        flags = self.quality if quality is None else quality
        return {
            "localDate": self.day.isoformat(),
            "timezone": self.binding["reportingTimezone"],
            "startMidnightMicros": str(self.start),
            "endMidnightMicros": str(self.end),
            "qualityIssues": [key for key in QUALITY_ORDER if key in flags],
        }

    def begin(self, row, path):
        self.day = row["local"].date()
        self.start, self.end = day_bounds(self.day, self.zone, path)
        self.rows, self.accepted, self.targets, self.hours = [], [], [], {}
        self.quality = set() if row["tick"] == self.start else {"incomplete_day"}

    def add(self, row, parent, target, gap):
        self.rows.append(row)
        if self.unoccupied:
            local_hour = row["local"].replace(minute=0, second=0, microsecond=0)
            hour = tick_of(local_hour)
            self.hours.setdefault(hour, {"local": local_hour.isoformat(), "rows": []})
        if gap and len(self.rows) > 1:
            self.quality.add("data_gap")
        if parent["parent"] == "unknown":
            self.quality.add("missing_evidence")
            return "unknown", "unknown", parent["reason"]
        if parent["parent"] == "excluded":
            return "excluded", "excluded", parent["reason"]
        self.accepted.append(row)
        if self.unoccupied:
            if occupied(row["local"], self.binding["schedule"]):
                return "excluded", "leaf_not_applicable", "leaf_not_applicable"
            self.targets.append(row)
            self.hours[tick_of(row["local"].replace(minute=0, second=0, microsecond=0))][
                "rows"
            ].append(row)
        elif target is None:
            self.quality.add("missing_evidence")
            return "unknown", "unknown", "missing_evidence"
        else:
            self.targets.append(target)
        return "eligible", "collecting", None

    def finish(self, tick, gap):
        quality = set(self.quality)
        if gap:
            quality.add("data_gap")
        if not quality:
            if not self.accepted:
                quality.add("no_eligible_data")
            elif len(self.accepted) < self.p["minimumSamples"] or (
                not self.unoccupied and len(self.targets) < self.p["minimumSamples"]
            ):
                quality.add("insufficient_count")
        reason = next((key for key in QUALITY_ORDER if key in quality), None)
        record = blank_record(self.spec["collectorIds"][0], self.rows, tick)
        record.update(kind="local-date", calendar=self.calendar(quality))
        if self.unoccupied:
            self.unoccupied_record(record, reason)
        else:
            unit = self.spec["sourceUnitMetrics"]["targetRange"]
            metric = unavailable(
                unit, "no_eligible_data" if reason == "no_eligible_data" else "target_unavailable"
            )
            numeric = None
            if self.targets:
                try:
                    numeric = subtract(max(self.targets), min(self.targets))
                    metric = available(numeric, unit)
                except ArithmeticUnavailable:
                    metric = unavailable(unit, "arithmetic_unavailable")
            record["metrics"]["targetRange"] = metric
            if reason:
                record["components"] = [
                    component(self.spec["namedComponentOrder"][0], None, reason, skipped=True)
                ]
                record.update(status="not_assessed", reason=reason)
            elif numeric is None:
                reason = "arithmetic_unavailable" if self.targets else "target_unavailable"
                record.update(status="not_assessed", reason=reason)
                record["components"] = [
                    component(self.spec["namedComponentOrder"][0], None, reason)
                ]
            else:
                allowance = next(
                    self.p[name]
                    for name in (
                        "satResetAllowance",
                        "ductPressureResetAllowance",
                        "loopPressureResetAllowance",
                        "supplyWaterResetAllowance",
                    )
                    if name in self.p
                )
                truth = (
                    numeric <= allowance
                    if self.condition.endswith("no-sat-target-reset")
                    else numeric < allowance
                )
                record.update(status="fault" if truth else "pass", reason=None)
                record["components"] = [component(self.spec["namedComponentOrder"][0], truth)]
        record["metrics"]["parentEligibleCount"] = available(float(len(self.accepted)), "count")
        if not self.unoccupied:
            record["metrics"]["targetEligibleCount"] = available(float(len(self.targets)), "count")
        return record

    def unoccupied_record(self, record, quality_reason):
        count = len(self.targets)
        on = sum(row["proof"] == "on" for row in self.targets)
        record["metrics"] = {
            "unoccupiedRunPercent": unavailable(
                "%", quality_reason or "unobserved", skipped=bool(quality_reason)
            ),
            "unoccupiedSampleCount": available(float(count), "count"),
            "unoccupiedOnCount": available(float(on), "count"),
        }
        companion: dict[str, Any] = {
            "id": "unoccupiedPressureInconsistency",
            "state": "not_evaluated",
            "reason": quality_reason,
            "metrics": {
                "meanUnoccupiedPressure": unavailable(
                    "inH2O", quality_reason or "short_circuit", skipped=True
                )
            },
        }
        reason, truth = quality_reason, None
        if not reason and not count:
            reason = "no_unoccupied_data"
            record["calendar"]["qualityIssues"].append(reason)
            companion.update(state="not_assessed", reason=reason)
            companion["metrics"]["meanUnoccupiedPressure"] = unavailable("inH2O", "unobserved")
        elif not reason:
            percentage = divide(multiply(100.0, float(on)), float(count))
            record["metrics"]["unoccupiedRunPercent"] = available(percentage, "%")
            truth = percentage > self.p["unoccupiedRunThreshold"]
            if truth:
                companion["reason"] = "short_circuit"
            else:
                try:
                    pressure = mean(row["means"]["ductPressure"] for row in self.targets)
                    companion["metrics"]["meanUnoccupiedPressure"] = available(pressure, "inH2O")
                    companion.update(
                        state="fault"
                        if pressure >= self.p["unoccupiedPressureThreshold"]
                        else "pass",
                        reason=None,
                    )
                except ArithmeticUnavailable:
                    companion.update(state="not_assessed", reason="arithmetic_unavailable")
                    companion["metrics"]["meanUnoccupiedPressure"] = unavailable(
                        "inH2O", "arithmetic_unavailable"
                    )
        record.update(
            status="not_assessed" if truth is None else ("fault" if truth else "pass"),
            reason=reason,
        )
        record["components"] = [component("runFractionAbove", truth, reason, skipped=bool(reason))]
        record["companions"] = [companion]
        hours = []
        for tick, hour in sorted(self.hours.items()):
            rows = hour["rows"]
            running = sum(row["proof"] == "on" for row in rows)
            percentage = (
                available(divide(multiply(100.0, float(running)), float(len(rows))), "%")
                if rows
                else unavailable("%", "unobserved")
            )
            hours.append(
                {
                    "hourStartMicros": str(tick),
                    "localHourWithOffset": hour["local"],
                    "unoccupiedSampleCount": len(rows),
                    "onCount": running,
                    "runPercent": percentage,
                }
            )
        record["hourlyObservations"] = hours

    def pending(self):
        if not self.rows:
            return []
        quality = self.quality | {"incomplete_day"}
        return [
            {
                "collectorId": self.spec["collectorIds"][0],
                "kind": "local-date",
                "bounds": bounds(self.rows),
                "reason": "incomplete_day",
                "calendar": self.calendar(quality),
                "qualityIssues": [key for key in QUALITY_ORDER if key in quality],
            }
        ]
