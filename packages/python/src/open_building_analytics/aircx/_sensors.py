"""Independent parallel mixing/open collectors with persistent same-test latches."""

from ._clock import elapsed_compare
from ._numbers import mean, subtract
from ._results import Calculation, blank_record, both, bounds, either

MIX = "econ.sensor.mixing"
OPEN = "econ.sensor.fully-open"
MIX_METRICS = {
    "meanOutdoorMinusMixed": "°F difference",
    "meanReturnMinusMixed": "°F difference",
    "meanMixedMinusOutdoor": "°F difference",
    "meanMixedMinusReturn": "°F difference",
}
MIX_COMPONENTS = [
    "outdoorMinusMixedAbove",
    "returnMinusMixedAbove",
    "mixedMinusOutdoorAbove",
    "mixedMinusReturnAbove",
]


class Sensors:
    def __init__(self, p, emit, abort):
        self.p, self.emit, self.abort = p, emit, abort
        self.rows = {MIX: [], OPEN: []}
        self.pass_at = {"mixing": None, "fullyOpen": None}
        self.latches = {"mixing": False, "fullyOpen": False}
        self.open_start = None
        self.expired = set()

    def clear(self, tick, reason):
        for collector, rows in self.rows.items():
            if rows:
                self.abort.append(
                    {
                        "collectorId": collector,
                        "bounds": bounds(rows),
                        "interruptedAtMicros": str(tick),
                        "reason": reason,
                    }
                )
            rows.clear()
        self.pass_at = {"mixing": None, "fullyOpen": None}
        self.open_start = None
        self.expired.clear()

    def result(self, record, test, tick):
        if record["status"] == "fault":
            self.latches[test] = True
            self.pass_at[test] = None
        elif record["status"] == "pass":
            self.latches[test] = False
            self.pass_at[test] = tick
            self.expired.discard(test)
        self.emit(record)

    def mixing_record(self, rows, tick, blocked=None):
        c = Calculation(blank_record(MIX, rows, tick), MIX_METRICS, MIX_COMPONENTS, blocked)
        if blocked:
            return c.finish(None, blocked), False

        def test(metric, component, left, right):
            value = c.metric(
                metric, lambda: mean(subtract(r["means"][left], r["means"][right]) for r in rows)
            )
            return c.test(component, value, lambda v: v > self.p["mixingAllowance"])

        first = test(
            "meanOutdoorMinusMixed", MIX_COMPONENTS[0], "outdoorTemperature", "mixedTemperature"
        )
        second = (
            test("meanReturnMinusMixed", MIX_COMPONENTS[1], "returnTemperature", "mixedTemperature")
            if first is not False
            else False
        )
        left = both(first, second)
        if left is True:
            truth = True
        else:
            third = test(
                "meanMixedMinusOutdoor", MIX_COMPONENTS[2], "mixedTemperature", "outdoorTemperature"
            )
            fourth = (
                test(
                    "meanMixedMinusReturn",
                    MIX_COMPONENTS[3],
                    "mixedTemperature",
                    "returnTemperature",
                )
                if third is not False
                else False
            )
            truth = either(left, both(third, fourth))
        return c.finish(truth), c.failed

    def update(self, row):
        tick, p = row["tick"], self.p
        for test, passed in self.pass_at.items():
            if passed is not None and tick - passed > 3_600_000_000:
                self.pass_at[test] = None
                self.expired.add(test)
        failed = False
        mixing = self.rows[MIX]
        mixing.append(row)
        span = tick - mixing[0]["tick"]
        if elapsed_compare(span, p["mixingMaximumSpanSeconds"]):
            record, arithmetic = self.mixing_record(mixing, tick, "maximum_span_exceeded")
            self.result(record, "mixing", tick)
            mixing.clear()
            failed |= arithmetic
        elif (
            elapsed_compare(span, p["mixingWindowSeconds"])
            and len(mixing) >= p["mixingMinimumSamples"]
        ):
            record, arithmetic = self.mixing_record(mixing, tick)
            self.result(record, "mixing", tick)
            mixing.clear()
            failed |= arithmetic
        opened = row["means"]["outdoorDamperCommand"] > p["fullyOpenDamperThreshold"]
        if not opened:
            if self.rows[OPEN]:
                self.abort.append(
                    {
                        "collectorId": OPEN,
                        "bounds": bounds(self.rows[OPEN]),
                        "interruptedAtMicros": str(tick),
                        "reason": "leaf_not_applicable",
                    }
                )
            self.rows[OPEN].clear()
            self.open_start = None
            self.pass_at["fullyOpen"] = None
            self.expired.discard("fullyOpen")
        else:
            starting = self.open_start is None
            if starting:
                self.open_start = tick
            if not starting and elapsed_compare(
                tick - self.open_start, p["openStabilizationSeconds"]
            ):
                self.rows[OPEN].append(row)
            if len(self.rows[OPEN]) > p["openMinimumSamplesExclusive"]:
                c = Calculation(
                    blank_record(OPEN, self.rows[OPEN], tick),
                    {"meanAbsoluteOutdoorMixedDifference": "°F difference"},
                    ["meanAbsoluteDifferenceAbove"],
                )
                value = c.metric(
                    "meanAbsoluteOutdoorMixedDifference",
                    lambda: mean(
                        abs(
                            subtract(
                                r["means"]["outdoorTemperature"], r["means"]["mixedTemperature"]
                            )
                        )
                        for r in self.rows[OPEN]
                    ),
                )
                truth = c.test(
                    "meanAbsoluteDifferenceAbove", value, lambda v: v > p["openAllowance"]
                )
                self.result(c.finish(truth), "fullyOpen", tick)
                failed |= c.failed
                self.rows[OPEN].clear()
                self.open_start = None
        qualification, reason = self.qualification(opened)
        return qualification, reason, failed

    def qualification(self, opened=False):
        if any(self.latches.values()):
            return "blocked_problem", "sensor_problem"
        needed = ["mixing", "fullyOpen"] if opened else ["mixing"]
        if all(self.pass_at[test] is not None for test in needed):
            return "qualified", None
        return "unknown", "sensor_stale" if any(
            test in self.expired for test in needed
        ) else "sensor_unknown"

    def exposure(self):
        return dict(self.latches), {
            key: str(value) if value is not None else None for key, value in self.pass_at.items()
        }

    def pending(self):
        result = []
        for collector in (MIX, OPEN):
            rows = self.rows[collector]
            if rows:
                span = rows[-1]["tick"] - rows[0]["tick"]
                reason = "window_pending"
                if (
                    collector == MIX
                    and elapsed_compare(span, self.p["mixingWindowSeconds"])
                    and len(rows) < self.p["mixingMinimumSamples"]
                ):
                    reason = "insufficient_count"
                result.append(
                    {
                        "collectorId": collector,
                        "kind": "window",
                        "bounds": bounds(rows),
                        "reason": reason,
                        "calendar": None,
                        "qualityIssues": [],
                    }
                )
            elif collector == OPEN and self.open_start is not None:
                result.append(
                    {
                        "collectorId": OPEN,
                        "kind": "window",
                        "bounds": None,
                        "reason": "warmup",
                        "calendar": None,
                        "qualityIssues": [],
                    }
                )
        return result
