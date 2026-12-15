"""Native airside, hot-water and downstream economizer window predicates."""

from ._numbers import divide, mean, multiply, subtract
from ._results import Calculation, blank_record, both, either
from ._tracking import tracking


def ordinary(condition, rows, tick, spec, p, binding, associated, blocked=None):
    record = blank_record(spec["collectorIds"][0], rows, tick)
    c = Calculation(record, spec["sourceUnitMetrics"], spec["namedComponentOrder"], blocked)
    leaf = condition.rsplit(".", 1)[1]
    truth = None

    def temporal(role):
        return mean(row["means"][role] for row in rows)

    if not blocked:
        if leaf in {"low-sat", "high-sat"}:

            def fraction(role, threshold):
                return multiply(
                    mean(
                        divide(
                            float(sum(v > threshold for v in r["members"][role])),
                            float(len(r["members"][role])),
                        )
                        for r in rows
                    ),
                    100.0,
                )

            if leaf == "low-sat":
                value = c.metric(
                    "reheatFractionPercent", lambda: fraction("zoneReheat", p["reheatOnThreshold"])
                )
                first = c.test(
                    "reheatFractionAbove", value, lambda v: v > p["reheatFractionThreshold"]
                )
                if first is not False:
                    second = c.test(
                        "meanReheatAbove",
                        c.metric("meanReheatCommand", lambda: temporal("zoneReheat")),
                        lambda v: v > p["meanReheatThreshold"],
                    )
                    truth = both(first, second)
                else:
                    truth = False
            else:
                value = c.metric(
                    "highDamperFractionPercent",
                    lambda: fraction("zoneDampers", p["highDamperThreshold"]),
                )
                first = c.test(
                    "highDamperFractionAbove", value, lambda v: v > p["highDamperFractionThreshold"]
                )
                if first is not False:
                    second = c.test(
                        "reheatFractionBelow",
                        c.metric(
                            "reheatFractionPercent",
                            lambda: fraction("zoneReheat", p["reheatOnThreshold"]),
                        ),
                        lambda v: v < p["reheatFractionThreshold"],
                    )
                    truth = both(first, second)
                else:
                    truth = False
        elif leaf in {"low-duct-pressure", "high-duct-pressure"}:
            dampers = sorted((r["means"]["zoneDampers"] for r in rows), reverse=True)
            middle = (len(dampers) + 1) // 2
            value = c.metric("upperHalfMeanDamper", lambda: mean(dampers[:middle]))
            if leaf == "high-duct-pressure":
                truth = c.test(
                    "upperHalfAtMost", value, lambda v: v <= p["highPressureDamperThreshold"]
                )
            else:
                first = c.test(
                    "upperHalfAbove", value, lambda v: v > p["pressureUpperDamperThreshold"]
                )
                if first is not False:
                    second = c.test(
                        "lowerHalfAbove",
                        c.metric("lowerHalfMeanDamper", lambda: mean(dampers[middle:])),
                        lambda v: v > p["pressureLowerDamperThreshold"],
                    )
                    truth = both(first, second)
                else:
                    truth = False
        elif leaf in {"high-loop-pressure", "high-supply-water-temperature"}:
            pressure = leaf == "high-loop-pressure"
            pump = c.metric("meanPumpCommand", lambda: temporal("pumpCommands"))
            first = c.test(
                "pumpAbove" if pressure else "pumpBelow",
                pump,
                (lambda v: v > p["highPressurePumpThreshold"])
                if pressure
                else (lambda v: v < p["highSupplyPumpThreshold"]),
            )
            if first is not False:
                name, role, component_name, threshold = (
                    (
                        "meanOutdoorTemperature",
                        "outdoorTemperature",
                        "outdoorAbove",
                        "highPressureOutdoorThreshold",
                    )
                    if pressure
                    else (
                        "meanSupplyWaterTemperature",
                        "supplyWaterTemperature",
                        "supplyAbove",
                        "highSupplyWaterThreshold",
                    )
                )
                second = c.test(
                    component_name,
                    c.metric(name, lambda: temporal(role)),
                    lambda v: v > p[threshold],
                )
                truth = both(first, second)
            else:
                truth = False
        elif leaf == "low-water-delta-t":
            delta = c.metric(
                "meanPairedWaterDelta",
                lambda: mean(
                    subtract(
                        r["means"]["supplyWaterTemperature"], r["means"]["returnWaterTemperature"]
                    )
                    for r in rows
                ),
            )
            deficit = (
                c.metric("deltaDeficit", lambda: subtract(p["desiredWaterDifference"], delta))
                if delta is not None
                else None
            )
            if delta is None:
                c.record["metrics"]["deltaDeficit"]["state"] = "unavailable"
                c.record["metrics"]["deltaDeficit"]["reason"] = "arithmetic_unavailable"
            truth = c.test(
                "deltaDeficitAbove", deficit, lambda v: v > p["waterDifferenceDeficitAllowance"]
            )
        else:
            truth = econ_leaf(leaf, rows, p, c)
    record = c.finish(truth, blocked)
    if spec["companionOrder"] and associated:
        if blocked:
            record["companions"] = [
                {
                    "id": spec["companionOrder"][0],
                    "state": "not_evaluated",
                    "reason": blocked,
                    "metrics": {},
                }
            ]
        else:
            record["companions"] = [
                tracking(spec["companionOrder"][0], rows, binding, p, associated)
            ]
    return record, c.failed


def econ_leaf(leaf, rows, p, c):
    def thermal():
        return multiply(
            mean(
                divide(
                    subtract(r["means"]["mixedTemperature"], r["means"]["returnTemperature"]),
                    subtract(r["means"]["outdoorTemperature"], r["means"]["returnTemperature"]),
                )
                for r in rows
            ),
            100.0,
        )

    def damper_mean():
        return mean(r["means"]["outdoorDamperCommand"] for r in rows)

    if leaf == "unnecessary-economizing":
        return c.test(
            "damperAbove",
            c.metric("meanDamper", damper_mean),
            lambda v: v > p["excessDamperThreshold"],
        )
    if leaf == "insufficient-economizing":
        damper = c.metric("meanDamper", damper_mean)
        first = c.test("damperBelow", damper, lambda v: v < p["economizingDamperThreshold"])
        if first is True:
            return True
        second = c.test("damperAtLeast", damper, lambda v: v >= p["economizingDamperThreshold"])
        fraction = c.test(
            "fractionBelow",
            c.metric("meanThermalOutdoorFraction", thermal),
            lambda v: v < p["economizingFractionThreshold"],
        )
        return either(first, both(second, fraction))
    q = c.metric("meanThermalOutdoorFraction", thermal)
    reliable = c.test("reliableFraction", q, lambda v: 0.0 < v < 125.0)
    if reliable is not True:
        if reliable is False:
            c.record["reason"] = "unreliable_fraction"
        return None
    if leaf == "excess-outdoor-intake":
        damper = c.test(
            "damperExcess",
            c.metric("meanDamper", damper_mean),
            lambda v: v > p["excessDamperThreshold"],
        )
        fraction = c.test(
            "fractionExcess",
            c.metric("fractionExcess", lambda: subtract(q, p["desiredOutdoorFraction"])),
            lambda v: v > p["excessOutdoorFractionAllowance"],
        )
        return either(damper, fraction)
    return c.test(
        "fractionShortfall",
        c.metric("fractionShortfall", lambda: subtract(p["desiredOutdoorFraction"], q)),
        lambda v: v > p["insufficientOutdoorFractionAllowance"],
    )
