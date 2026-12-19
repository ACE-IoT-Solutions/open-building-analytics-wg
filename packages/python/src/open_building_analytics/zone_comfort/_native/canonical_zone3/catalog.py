"""Closed three-rule selection, direct canonical quantities and seconds."""

from typing import Any

PROFILE = "oba-zone-comfort-si-pandas-v1"
SOURCE_PROFILE = "openfdd-zone-comfort-pandas-16b34032-source-v1"
RULES: dict[str, dict[str, Any]] = {
    "openfdd.zone-co2-hi": dict(
        source="ZONE-CO2-HI",
        kernel="co2_high",
        kinds=("vav", "zone_other", "heatpump", "baseboard"),
        required=("zone_air_co2",),
        optional=("occupancy_status",),
        defaults={"co2_high_ratio": 0.001},
    ),
    "openfdd.zone-rh": dict(
        source="ZONE-RH",
        kernel="relative_humidity",
        kinds=("vav", "zone_other", "heatpump", "baseboard", "ahu"),
        required=(),
        optional=(
            "zone_air_relative_humidity",
            "return_air_relative_humidity",
            "occupancy_status",
            "supply_fan_operating_status",
            "supply_fan_command",
        ),
        defaults={"rh_low_ratio": 0.3, "rh_high_ratio": 0.6},
    ),
    "openfdd.zone-temp-sp": dict(
        source="ZONE-TEMP-SP",
        kernel="temperature_setpoints",
        kinds=("vav", "zone_other", "heatpump", "baseboard"),
        required=("zone_air_temperature",),
        optional=(
            "zone_cooling_air_temperature_setpoint",
            "zone_heating_air_temperature_setpoint",
            "zone_air_temperature_setpoint",
            "occupancy_status",
        ),
        defaults={"temp_tol": 2.777778},
    ),
}
COMMON = dict(
    confirm_seconds=300.0,
    startup_seconds=0.0,
    minimum_active_coverage_pct=5.0,
    min_valid_coverage=0.5,
    require_occupied=True,
    require_operational_gates=True,
)
RUN_PROOF_EXEMPT = frozenset(RULES)
SIGNALS = frozenset(
    (
        "supply_fan_operating_status",
        "supply_fan_command",
        "boiler_operating_status",
        "chilled_water_pump_operating_status",
        "chiller_operating_status",
        "compressor_operating_status",
        "equipment-enable",
        "hw-pump-status",
        "operating_mode_status",
        "pump_operating_status",
        "chilled_water_pump_command",
        "cooling_tower_fan_command",
        "hw-pump-cmd",
        "pump-cmd",
        "return_fan_command",
    )
)
OCCUPANCY = frozenset(("occupancy_status", "occ_mode", "occ-mode"))
