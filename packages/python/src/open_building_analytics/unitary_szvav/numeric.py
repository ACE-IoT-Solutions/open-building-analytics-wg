"""Ordered binary64 primitives and strong three-valued native SZ predicates."""

from dataclasses import dataclass
import math
import operator

RANK = [
    "arithmetic_unavailable",
    "missing_required_input",
    "structural_branch_unavailable",
    "input_ineligible",
    "mode_delay",
    "measurement_warmup",
    "transition_history_warmup",
]


@dataclass(frozen=True)
class Value:
    value: float | bool | None
    reason: str | None = None


def unknown(reason):
    return Value(None, reason)


def reason(values):
    reasons = [v.reason for v in values if v.value is None]
    return min(reasons, key=lambda x: RANK.index(x) if x in RANK else -1)


def number(x):
    if type(x) not in (int, float):
        return unknown("missing_required_input")
    try:
        v = float(x)
    except OverflowError:
        return unknown("missing_required_input")
    return Value(v) if math.isfinite(v) else unknown("missing_required_input")


def primitive(fn, *values):
    if any(v.value is None for v in values):
        return unknown(reason(values))
    try:
        result = fn(*(v.value for v in values))
    except (OverflowError, ValueError, ZeroDivisionError):
        return unknown("arithmetic_unavailable")
    return Value(result) if math.isfinite(result) else unknown("arithmetic_unavailable")


def add(a, b):
    return primitive(operator.add, a, b)


def sub(a, b):
    return primitive(operator.sub, a, b)


def mul(a, b):
    return primitive(operator.mul, a, b)


def div(a, b):
    if b.value == 0:
        return unknown("input_ineligible")
    return primitive(operator.truediv, a, b)


def absolute(a):
    return primitive(abs, a)


def root(a):
    return primitive(math.sqrt, a)


def compare(op, a, b):
    return primitive(op, a, b)


def conjunction(a, b):
    if a.value is False or b.value is False:
        return Value(False)
    return unknown(reason([a, b])) if a.value is None or b.value is None else Value(True)


def disjunction(a, b):
    if a.value is True or b.value is True:
        return Value(True)
    return unknown(reason([a, b])) if a.value is None or b.value is None else Value(False)


def predicate(condition, v):
    """Literal native functions; no registry interpreter or algebraic rewrites."""
    lt, gt, ge, le = operator.lt, operator.gt, operator.ge, operator.le
    if condition == 2:
        return compare(
            lt,
            add(v["Mmean"], v["eM"]),
            primitive(min, sub(v["Rmean"], v["eR"]), sub(v["Omean"], v["eO"])),
        )
    if condition == 3:
        return compare(
            gt,
            sub(v["Mmean"], v["eM"]),
            primitive(max, add(v["Rmean"], v["eR"]), add(v["Omean"], v["eO"])),
        )
    if condition == 4:
        return compare(gt, v["transitions"], v["maxTransitions"])
    if condition == 5:
        return compare(le, add(v["Smean"], v["eS"]), add(sub(v["Mmean"], v["eM"]), v["fanRise"]))
    if condition == 6:
        guard = compare(ge, absolute(sub(v["Rmean"], v["Omean"])), v["minimumSeparationK"])
        if guard.value is not True:
            return unknown("input_ineligible") if guard.value is False else guard
        distance = compare(
            gt, absolute(sub(v["Rmean"], v["Mmean"])), absolute(sub(v["Omean"], v["Mmean"]))
        )
        fraction = compare(
            gt,
            absolute(sub(v["selectedOutdoorFraction"], v["minimumOutdoorFraction"])),
            v["flowErrorPercentagePoints"],
        )
        return disjunction(distance, fraction)
    if condition == 7:
        return conjunction(
            compare(lt, v["Smean"], sub(v["SP"], v["eS"])), compare(ge, v["H"], v["fullCommand"])
        )
    if condition == 8:
        return compare(
            gt,
            absolute(sub(sub(v["Smean"], v["fanRise"]), v["Mmean"])),
            root(add(mul(v["eS"], v["eS"]), mul(v["eM"], v["eM"]))),
        )
    if condition == 9:
        return compare(gt, sub(v["Omean"], v["eO"]), add(sub(v["SP"], v["fanRise"]), v["eS"]))
    if condition == 10:
        return compare(
            gt,
            absolute(sub(v["Mmean"], v["Omean"])),
            root(add(mul(v["eM"], v["eM"]), mul(v["eO"], v["eO"]))),
        )
    if condition == 11:
        return compare(lt, add(v["Omean"], v["eO"]), sub(sub(v["SP"], v["fanRise"]), v["eS"]))
    if condition == 12:
        return compare(ge, sub(sub(v["Smean"], v["eS"]), v["fanRise"]), add(v["Mmean"], v["eM"]))
    if condition == 13:
        return conjunction(
            compare(gt, v["Smean"], add(v["CSP"], v["eS"])), compare(ge, v["C"], v["fullCommand"])
        )
    if condition == 14:
        return compare(
            ge,
            sub(v["CEmean"], v["CLmean"]),
            sub(root(add(mul(v["eCE"], v["eCE"]), mul(v["eCL"], v["eCL"]))), v["includedFanRise"]),
        )
    if condition == 15:
        return compare(
            ge,
            sub(v["HLmean"], v["HEmean"]),
            add(root(add(mul(v["eHE"], v["eHE"]), mul(v["eHL"], v["eHL"]))), v["includedFanRise"]),
        )
    raise ValueError("Unselected condition")
