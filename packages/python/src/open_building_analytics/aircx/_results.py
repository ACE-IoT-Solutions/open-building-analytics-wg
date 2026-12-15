"""Qualified record construction and three-valued numerical predicate evidence."""

from ._numbers import ArithmeticUnavailable, available, component, unavailable


def bounds(rows: list) -> dict:
    return {
        "firstSampleMicros": str(rows[0]["tick"]),
        "lastSampleMicros": str(rows[-1]["tick"]),
        "sampleCount": len(rows),
        "spanMicroseconds": str(rows[-1]["tick"] - rows[0]["tick"]),
    }


def blank_record(collector: str, rows: list, tick: int) -> dict:
    return {
        "collectorId": collector,
        "kind": "window",
        "bounds": bounds(rows),
        "emittedAtMicros": str(tick),
        "status": "not_assessed",
        "reason": None,
        "calendar": None,
        "metrics": {},
        "components": [],
        "companions": [],
        "hourlyObservations": [],
    }


class Calculation:
    def __init__(self, record: dict, metrics: dict, components: list, blocked: str | None = None):
        self.record = record
        self.units = metrics
        self.component_names = components
        self.components = {}
        self.record["metrics"] = {
            name: unavailable(unit, blocked or "short_circuit", skipped=True)
            for name, unit in metrics.items()
        }
        self.blocked = blocked
        self.failed = False

    def metric(self, name: str, calculate):
        try:
            value = calculate()
            self.record["metrics"][name] = available(value, self.units[name])
            return value
        except ArithmeticUnavailable:
            self.record["metrics"][name] = unavailable(self.units[name], "arithmetic_unavailable")
            self.failed = True
            return None

    def test(self, name: str, value, predicate):
        truth = predicate(value) if value is not None else None
        self.components[name] = component(name, truth, "arithmetic_unavailable")
        return truth

    def finish(self, truth, reason: str | None = None) -> dict:
        record = self.record
        reason = (
            reason
            or record["reason"]
            or self.blocked
            or ("arithmetic_unavailable" if truth is None else None)
        )
        record["status"] = "not_assessed" if truth is None else ("fault" if truth else "pass")
        record["reason"] = reason if truth is None else None
        record["components"] = [
            self.components.get(
                name, component(name, None, self.blocked or "short_circuit", skipped=True)
            )
            for name in self.component_names
        ]
        return record


def both(first, second):
    if first is False or second is False:
        return False
    return True if first is True and second is True else None


def either(first, second):
    if first is True or second is True:
        return True
    return False if first is False and second is False else None
