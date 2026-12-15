"""Twenty-eight handwritten NIST-table comparisons, with checked binary64 intermediates."""

import math

ROLES = {
    "S": "discharge_air_temperature",
    "SP": "discharge_air_temperature_setpoint",
    "M": "mixed_air_temperature",
    "R": "return_air_temperature",
    "O": "outdoor_air_intake_temperature",
    "co": "apar_economizer_changeover_temperature",
    "h": "heating_valve_position_command",
    "c": "cooling_valve_position_command",
    "d": "outdoor_air_intake_damper_position_command",
}
SIGNALS = {
    1: ("S", "M"),
    2: ("M", "R", "O"),
    3: ("h", "SP", "S"),
    4: ("h",),
    5: ("O", "SP"),
    6: ("S", "R"),
    7: ("S", "M"),
    8: ("O", "SP"),
    9: ("O", "co"),
    10: ("O", "M"),
    11: ("S", "M"),
    12: ("S", "R"),
    13: ("c", "S", "SP"),
    14: ("c",),
    15: ("O", "co"),
    16: ("S", "M"),
    17: ("S", "R"),
    18: ("M", "R", "O"),
    19: ("c", "S", "SP"),
    20: ("c",),
    21: ("h", "c", "d"),
    22: ("h", "c"),
    23: ("h", "d"),
    24: ("c", "d"),
    25: ("S", "SP"),
    26: ("M", "R", "O"),
    27: ("M", "R", "O"),
    28: (),
}
MODES = {
    n: (1,)
    if n <= 4
    else (2,)
    if n <= 7
    else (3,)
    if n <= 14
    else (4,)
    if n <= 20
    else (5,)
    if n <= 24
    else (1, 2, 3, 4, 5)
    for n in range(1, 29)
}


def checked(value):
    if not math.isfinite(value):
        raise ArithmeticError("unrepresentable_arithmetic")
    return value


def predicate(number: int, v: dict, p: dict, transitions: int = 0):
    """Return (raw, eligibility). Every required operand is checked before calling."""
    et = p.get("temperatureAllowance", 0)
    fs, fr = p.get("supplyFanRise", 0), p.get("returnFanRise", 0)
    eh, ec, ed = p["heatingTolerance"], p["coolingTolerance"], p["damperTolerance"]
    if number == 1:
        return v["S"] < checked(checked(v["M"] + fs) - et), True
    if number in (2, 18):
        separation = abs(checked(v["R"] - v["O"]))
        denominator = checked(v["O"] - v["R"])
        if separation < p["minimumTemperatureDifference"] or denominator == 0:
            return None, False
        estimate = checked(checked(v["M"] - v["R"]) / denominator)
        return abs(checked(estimate - p["minimumOutdoorFraction"])) > p["fractionAllowance"], True
    if number == 3:
        full = abs(checked(v["h"] - 1)) <= eh
        return full and checked(v["SP"] - v["S"]) >= et, True
    if number == 4:
        return abs(checked(v["h"] - 1)) <= eh, True
    if number == 5:
        return v["O"] > checked(checked(v["SP"] - fs) + et), True
    if number in (6, 12, 17):
        return v["S"] > checked(checked(v["R"] - fr) + et), True
    if number == 7:
        return abs(checked(checked(v["S"] - fs) - v["M"])) > et, True
    if number == 8:
        return v["O"] < checked(checked(v["SP"] - fs) - et), True
    if number == 9:
        return v["O"] > checked(v["co"] + et), True
    if number == 10:
        return abs(checked(v["O"] - v["M"])) > et, True
    if number in (11, 16):
        return v["S"] > checked(checked(v["M"] + fs) + et), True
    if number in (13, 19):
        full = abs(checked(v["c"] - 1)) <= ec
        return full and checked(v["S"] - v["SP"]) >= et, True
    if number in (14, 20):
        return abs(checked(v["c"] - 1)) <= ec, True
    if number == 15:
        return v["O"] < checked(v["co"] - et), True
    if number == 21:
        return v["c"] > ec and v["h"] > eh and ed < v["d"] < 1 - ed, True
    if number == 22:
        return v["h"] > eh and v["c"] > ec, True
    if number == 23:
        return v["h"] > eh and v["d"] > ed, True
    if number == 24:
        return ed < v["d"] < 1 - ed and v["c"] > ec, True
    if number == 25:
        return abs(checked(v["S"] - v["SP"])) > et, True
    if number == 26:
        return v["M"] < checked(min(v["R"], v["O"]) - et), True
    if number == 27:
        return v["M"] > checked(max(v["R"], v["O"]) + et), True
    if number == 28:
        return transitions > p["maximumTransitionsPerHour"], True
    raise ValueError("unknown APAR rule")
