//! PRIVATE numeric resolved-proof science, separate from physical startup.
use super::physical::Evidence;

const OWN: [&str; 9] = [
    "supply_fan_operating_status",
    "pump_operating_status",
    "chilled_water_pump_operating_status",
    "chiller_operating_status",
    "compressor_operating_status",
    "supply_fan_command",
    "chilled_water_pump_command",
    "condenser_water_pump_command",
    "cooling_tower_fan_command",
];

pub(crate) fn enabled(new: Option<f64>, old: f64) -> bool {
    new.unwrap_or(old) >= 0.5
}

pub(crate) fn derive(input: &Evidence, binding_resolved: bool) -> Option<(&[Option<f64>], &str)> {
    let lookup = |role: &str| {
        input
            .columns
            .iter()
            .find(|(name, values)| name == role && values.iter().any(Option::is_some))
    };
    if let Some((name, values)) = lookup("operating_status") {
        return Some((values, name));
    }
    if binding_resolved {
        return None;
    }
    for role in OWN {
        if let Some((name, values)) = lookup(role) {
            return Some((values, name));
        }
    }
    None
}

pub(crate) fn on(values: &[Option<f64>]) -> Vec<bool> {
    values
        .iter()
        .map(|value| value.is_some_and(|value| value > 0.05))
        .collect()
}
