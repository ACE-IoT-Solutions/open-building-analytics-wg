//! Explicit source/SI conversion; no magnitude or point-kind inference.
use super::{Error, Result};
use serde_json::Value;
pub(super) const ROLES: [&str; 30] = [
    "supply_condenser_water_temperature",
    "weather_service_air_wet_bulb_temperature",
    "weather_service_air_temperature",
    "weather_service_air_relative_humidity",
    "weather_service_air_dew_point_temperature",
    "cooling_tower_fan_command",
    "supply_fan_command",
    "supply_fan_operating_status",
    "fan-speed-feedback",
    "fan-current",
    "fan-power",
    "airflow-proof",
    "pump_operating_status",
    "chilled_water_pump_operating_status",
    "hw-pump-status",
    "chiller_operating_status",
    "compressor_operating_status",
    "pump-speed-feedback",
    "pump-current",
    "chiller_electric_current",
    "pump-power",
    "chiller_electric_power",
    "chilled_water_volume_flow_rate",
    "water-flow",
    "pump-cmd",
    "chilled_water_pump_command",
    "hw-pump-cmd",
    "equipment-enable",
    "operating_status",
    "condenser_water_pump_command",
];
pub(super) fn finite(value: &Value, code: &'static str, path: &str) -> Result<f64> {
    if !value.is_number() {
        return Err(Error::new(
            code,
            path,
            "Expected finite binary64 numeric value.",
        ));
    }
    value
        .as_f64()
        .filter(|n| n.is_finite())
        .ok_or_else(|| Error::new(code, path, "Expected finite binary64 numeric value."))
}
pub(super) fn kind(role: &str) -> Option<(&'static str, &'static str, &'static str)> {
    match role {
        "supply_condenser_water_temperature"
        | "weather_service_air_temperature"
        | "weather_service_air_wet_bulb_temperature"
        | "weather_service_air_dew_point_temperature" => Some(("K", "°C", "subtract273.15")),
        "fan-current" | "pump-current" | "chiller_electric_current" => Some(("A", "A", "identity")),
        "fan-power" | "pump-power" | "chiller_electric_power" => Some(("W", "kW", "divide1000")),
        "water-flow" | "chilled_water_volume_flow_rate" => Some(("m3/s", "L/s", "multiply1000")),
        "fan-speed-feedback" | "pump-speed-feedback" | "weather_service_air_relative_humidity" => {
            Some(("1", "%", "multiply100"))
        }
        "airflow-proof" => None,
        _ => Some(("1", "1", "identity")),
    }
}
pub(super) fn operation(name: &str, number: f64, path: &str) -> Result<f64> {
    let number = match name {
        "identity" => number,
        "subtract273.15" => number - 273.15,
        "divide1000" => number / 1000.0,
        "multiply1000" => number * 1000.0,
        "multiply100" => number * 100.0,
        "divide60" => number / 60.0,
        _ => {
            return Err(Error::new(
                "internal_invariant",
                path,
                "Unknown compiled conversion.",
            ))
        }
    };
    if !number.is_finite() {
        return Err(Error::new(
            "unit_conversion",
            path,
            "Declared unit conversion is not finite.",
        ));
    }
    Ok(number)
}
pub(super) fn convert(
    role: &str,
    value: &Value,
    canonical: bool,
    path: &str,
) -> Result<Option<f64>> {
    if value.is_null() {
        return Ok(None);
    }
    let number = finite(value, "columns", path)?;
    let name = if canonical {
        kind(role)
            .ok_or_else(|| {
                Error::new(
                    "unit_conversion",
                    path,
                    "No reviewed canonical conversion for this source-only channel.",
                )
            })?
            .2
    } else {
        "identity"
    };
    operation(name, number, path).map(Some)
}
