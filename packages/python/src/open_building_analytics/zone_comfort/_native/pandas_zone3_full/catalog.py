"""Literal zone-three Source-profile metadata, not canonical SI admission."""

from typing import Any

RULES: dict[str, dict[str, Any]] = {
    "ZONE-CO2-HI": {
        "kinds": ("vav", "zone_other", "heatpump", "baseboard"),
        "required": ("zone_air_co2",),
        "optional": ("occupancy_status",),
        "defaults": dict(co2_high_ppm=1000, require_occupied=1.0, confirm_min=5.0),
        "kernel": "co2_high",
    },
    "ZONE-RH": {
        "kinds": ("vav", "zone_other", "heatpump", "baseboard", "ahu"),
        "required": (),
        "optional": (
            "zone_air_relative_humidity",
            "return_air_relative_humidity",
            "occupancy_status",
            "supply_fan_operating_status",
            "supply_fan_command",
        ),
        "defaults": dict(rh_lo=30, rh_hi=60, require_occupied=1.0, confirm_min=5.0),
        "kernel": "relative_humidity",
    },
    "ZONE-TEMP-SP": {
        "kinds": ("vav", "zone_other", "heatpump", "baseboard"),
        "required": ("zone_air_temperature",),
        "optional": (
            "zone_cooling_air_temperature_setpoint",
            "zone_heating_air_temperature_setpoint",
            "zone_air_temperature_setpoint",
            "occupancy_status",
        ),
        "defaults": dict(temp_tol=2.777778, require_occupied=1.0, confirm_min=5.0),
        "kernel": "temperature_setpoints",
    },
}

# All three registry entries explicitly say operating_status: exempt. There is
# no global run-proof stage/denominator for this family; RH owns its fan fallback.
RUN_PROOF_EXEMPT = frozenset(RULES)
