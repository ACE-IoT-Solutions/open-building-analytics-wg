"""Independent optional ordinary-window tracking companion."""

from ._numbers import (
    ArithmeticUnavailable,
    available,
    divide,
    mean,
    multiply,
    subtract,
    unavailable,
)


def tracking(name: str, rows: list, binding: dict, p: dict, associated: tuple) -> dict:
    target, measured = associated
    obj = binding["optionalTargets"][target]
    result = {"id": name, "state": "not_assessed", "reason": None, "metrics": {}}
    if obj.get("kind") == "absent":
        result["reason"] = "target_unavailable"
        return result
    if any(row.get("target") is None for row in rows):
        result["reason"] = "missing_evidence"
        return result
    unit = (
        "°F" if obj["unit"] == "°C" else ("psi" if binding["groupId"] == "hot-water" else "inH2O")
    )
    units = {
        "meanAbsoluteTargetDifference": "°F difference" if unit == "°F" else unit,
        "meanTarget": unit,
        "trackingPercent": "%",
    }
    result["metrics"] = {key: unavailable(u, "arithmetic_unavailable") for key, u in units.items()}
    try:
        difference = mean(abs(subtract(row["target"], row["means"][measured])) for row in rows)
        result["metrics"]["meanAbsoluteTargetDifference"] = available(
            difference, units["meanAbsoluteTargetDifference"]
        )
        target_mean = mean(row["target"] for row in rows)
        result["metrics"]["meanTarget"] = available(target_mean, unit)
        percentage = multiply(divide(difference, target_mean), 100.0)
        result["metrics"]["trackingPercent"] = available(percentage, "%")
        result.update(state="fault" if percentage > p["trackingAllowance"] else "pass", reason=None)
    except ArithmeticUnavailable:
        result["reason"] = "arithmetic_unavailable"
    return result
