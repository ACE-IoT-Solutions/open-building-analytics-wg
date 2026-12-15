use super::{
    config::{Config, Rule},
    error::{Error, Result},
    input::cell,
};
use std::collections::BTreeMap;
type Row = BTreeMap<String, Option<f64>>;
pub(crate) fn fan(row: &Row) -> Option<bool> {
    cell(row, "supply_fan_operating_status")
        .or_else(|| cell(row, "supply_fan_command"))
        .map(|v| v > 0.05)
}
fn finite(value: f64, index: usize) -> Result<f64> {
    if value.is_finite() {
        Ok(value)
    } else {
        Err(Error::overflow(index))
    }
}
pub(crate) fn assess(row: &Row, config: &Config, startup: bool, index: usize) -> Result<bool> {
    let value = |name| cell(row, name);
    let parameter = |name| config.parameter(name);
    if config.rule.gated()
        && (fan(row) != Some(true)
            || parameter("requireRunProof") >= 0.5
                && !value("operating_status").is_some_and(|v| v > 0.05))
    {
        return Ok(false);
    }
    match config.rule {
        Rule::Duct => {
            let (Some(p), Some(sp)) = (
                value("discharge_air_static_pressure"),
                value("discharge_air_static_pressure_setpoint"),
            ) else {
                return Ok(false);
            };
            if fan(row) == Some(false) {
                return Ok(false);
            }
            if fan(row).is_none() && p.abs() <= parameter("pressureOnMinimum") {
                return Ok(false);
            }
            Ok(p > finite(sp + parameter("ductHighMargin"), index)?)
        }
        Rule::Sat => {
            if !startup {
                return Ok(false);
            }
            let (Some(s), Some(sp)) = (
                value("discharge_air_temperature"),
                value("discharge_air_temperature_setpoint"),
            ) else {
                return Ok(false);
            };
            Ok(finite(s - sp, index)?.abs() > parameter("satDeviation"))
        }
        Rule::Simultaneous => Ok(value("heating_valve_position_command")
            .is_some_and(|v| v > parameter("valveOpenPercent"))
            && value("cooling_valve_position_command")
                .is_some_and(|v| v > parameter("valveOpenPercent"))),
        Rule::Command => Ok(
            match (
                value("supply_fan_command"),
                value("supply_fan_operating_status"),
            ) {
                (Some(c), Some(s)) => (c > 0.05) != (s > 0.05),
                _ => false,
            },
        ),
        Rule::Damper => {
            let (Some(command), Some(m), Some(o)) = (
                value("outdoor_air_intake_damper_position_command"),
                value("mixed_air_temperature"),
                value("outdoor_air_intake_temperature"),
            ) else {
                return Ok(false);
            };
            Ok(command <= 5.0 && finite(m - o, index)?.abs() < parameter("leakDelta"))
        }
        Rule::Valve => {
            let (Some(c), Some(s)) = (
                value("cooling_valve_position_command"),
                value("discharge_air_temperature"),
            ) else {
                return Ok(false);
            };
            if c > 5.0 {
                return Ok(false);
            }
            let setpoint = match value("discharge_air_temperature_setpoint") {
                Some(sp) => s < finite(sp - parameter("supplyTemperatureError"), index)?,
                None => false,
            };
            if setpoint {
                return Ok(true);
            }
            Ok(match value("mixed_air_temperature") {
                Some(m) => s < finite(m - parameter("mixedTemperatureDelta"), index)?,
                None => false,
            })
        }
    }
}
