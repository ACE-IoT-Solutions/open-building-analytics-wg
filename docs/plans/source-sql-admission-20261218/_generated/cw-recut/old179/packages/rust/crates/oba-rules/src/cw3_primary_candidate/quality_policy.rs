//! Source policy data, not canonical role/ontology bounds. OpenFDD16b quality.py.
pub(crate) const BOUNDS: [(&str, f64, f64); 33] = [
    ("zone_air_temperature", 4.444444, 37.777778),
    ("zone-temp", 4.444444, 37.777778),
    ("discharge_air_temperature", 1.666667, 60.0),
    ("supply-air-temp", 1.666667, 60.0),
    ("mixed_air_temperature", -6.666667, 54.444444),
    ("return_air_temperature", 4.444444, 43.333333),
    ("outdoor_air_intake_temperature", -40.0, 54.444444),
    ("supply_chilled_water_temperature", 0.0, 26.666667),
    ("return_chilled_water_temperature", 0.0, 32.222222),
    ("supply_hot_water_temperature", 15.555556, 104.444444),
    ("return_hot_water_temperature", 10.0, 98.888889),
    ("discharge_air_volume_flow_rate", 0.0, 9438.94),
    ("supply-airflow", 0.0, 47194.7),
    ("airflow", 0.0, 47194.7),
    ("discharge_air_static_pressure", -497.68, 1493.04),
    ("chilled_water_pressure_delta", 0.0, 344737.85),
    ("chilled_water_volume_flow_rate", 0.0, 1261.804),
    ("water-flow", 0.0, 1261.804),
    ("cooling_valve_position_command", 0.0, 100.0),
    ("heating_valve_position_command", 0.0, 100.0),
    ("economizer-damper", 0.0, 100.0),
    ("oa-damper", 0.0, 100.0),
    ("damper_position", 0.0, 100.0),
    ("valve", 0.0, 100.0),
    ("fan-power", 0.0, 500.0),
    ("chiller_electric_power", 0.0, 5000.0),
    ("pump-power", 0.0, 500.0),
    ("elec-power", 0.0, 50000.0),
    ("fan-current", 0.0, 500.0),
    ("chiller_electric_current", 0.0, 2000.0),
    ("pump-current", 0.0, 500.0),
    ("fan-speed-feedback", 0.0, 100.0),
    ("pump-speed-feedback", 0.0, 100.0),
];
pub(crate) const STATUS: [&str; 11] = [
    "supply_fan_operating_status",
    "pump_operating_status",
    "chilled_water_pump_operating_status",
    "hw-pump-status",
    "chiller_operating_status",
    "compressor_operating_status",
    "boiler_operating_status",
    "occupancy_status",
    "occ-mode",
    "equipment-enable",
    "operating_mode_status",
];
pub(crate) const COMMAND: [&str; 5] = [
    "supply_fan_command",
    "pump-cmd",
    "chilled_water_pump_command",
    "hw-pump-cmd",
    "cooling_tower_fan_command",
];
pub(crate) const POSITION: [&str; 8] = [
    "cooling_valve_position_command",
    "heating_valve_position_command",
    "economizer-damper",
    "oa-damper",
    "damper_position",
    "valve",
    "fan-speed-feedback",
    "pump-speed-feedback",
];
pub(crate) const SENTINELS: [f64; 5] = [999.0, 888.0, -999.0, 9999.0, -9999.0];

pub(crate) fn family(role: &str) -> String {
    // Selected source role IDs are ASCII; hardware identities are separate.
    let name = role.replace('_', "-").to_ascii_lowercase();
    if BOUNDS.iter().any(|(known, _, _)| *known == name) {
        return name;
    }
    for (known, _, _) in BOUNDS {
        if name.contains(known) {
            return known.into();
        }
    }
    if name.ends_with("-status") || STATUS.contains(&name.as_str()) {
        return "status".into();
    }
    if name.ends_with("-cmd") || COMMAND.contains(&name.as_str()) {
        return "command".into();
    }
    name
}
