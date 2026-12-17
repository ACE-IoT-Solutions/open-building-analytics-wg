"""Handwritten declared IEEE unit adapter; no magnitude or point-kind inference."""

import math
from decimal import Decimal
from typing import cast

from .errors import CondenserWaterError

TEMPERATURE = frozenset(
    (
        "supply_condenser_water_temperature",
        "weather_service_air_temperature",
        "weather_service_air_wet_bulb_temperature",
        "weather_service_air_dew_point_temperature",
    )
)
CURRENT = frozenset(("fan-current", "pump-current", "chiller_electric_current"))
POWER = frozenset(("fan-power", "pump-power", "chiller_electric_power"))
FLOW = frozenset(("water-flow", "chilled_water_volume_flow_rate"))
RATIO = frozenset(
    ("fan-speed-feedback", "pump-speed-feedback", "weather_service_air_relative_humidity")
)
IDENTITY = frozenset(
    (
        "cooling_tower_fan_command",
        "supply_fan_command",
        "supply_fan_operating_status",
        "pump_operating_status",
        "chilled_water_pump_operating_status",
        "hw-pump-status",
        "chiller_operating_status",
        "compressor_operating_status",
        "pump-cmd",
        "chilled_water_pump_command",
        "hw-pump-cmd",
        "equipment-enable",
        "operating_status",
        "condenser_water_pump_command",
    )
)
OPAQUE = frozenset(("airflow-proof",))
ROLES = TEMPERATURE | CURRENT | POWER | FLOW | RATIO | IDENTITY | OPAQUE


def finite(value: object, code: str, path: str) -> float:
    if type(value) not in (Decimal, int, float):
        raise CondenserWaterError(code, path, "Expected finite binary64 numeric value.")
    try:
        number = float(cast(Decimal | int | float, value))
    except (ValueError, OverflowError) as error:
        raise CondenserWaterError(code, path, "Expected finite binary64 numeric value.") from error
    if not math.isfinite(number):
        raise CondenserWaterError(code, path, "Expected finite binary64 numeric value.")
    return number


def unit(role: str, canonical: bool) -> str | None:
    if role in OPAQUE:
        return None
    if role in TEMPERATURE:
        return "K" if canonical else "°C"
    if role in CURRENT:
        return "A"
    if role in POWER:
        return "W" if canonical else "kW"
    if role in FLOW:
        return "m3/s" if canonical else "L/s"
    if role in RATIO:
        return "1" if canonical else "%"
    if role in IDENTITY:
        return "1"
    raise CondenserWaterError("binding", "", "Unknown exact source role.")


def operation(name: str, number: float, path: str) -> float:
    if name == "subtract273.15":
        number = number - 273.15
    elif name == "divide1000":
        number = number / 1000.0
    elif name == "multiply1000":
        number = number * 1000.0
    elif name == "multiply100":
        number = number * 100.0
    elif name == "divide60":
        number = number / 60.0
    elif name != "identity":
        raise CondenserWaterError("internal_invariant", path, "Unknown compiled conversion.")
    if not math.isfinite(number):
        raise CondenserWaterError(
            "unit_conversion", path, "Declared unit conversion is not finite."
        )
    return number


def convert(role: str, value: object, canonical: bool, path: str) -> float | None:
    if value is None:
        return None
    if canonical and role in OPAQUE:
        raise CondenserWaterError(
            "unit_conversion",
            path,
            "No reviewed canonical conversion for this source-only channel.",
        )
    number = finite(value, "columns", path)
    name = "identity"
    if canonical:
        if role in TEMPERATURE:
            name = "subtract273.15"
        elif role in POWER:
            name = "divide1000"
        elif role in FLOW:
            name = "multiply1000"
        elif role in RATIO:
            name = "multiply100"
    return operation(name, number, path)
