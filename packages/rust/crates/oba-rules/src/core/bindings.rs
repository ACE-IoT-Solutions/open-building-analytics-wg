//! Bind role names once; per-observation processing uses fixed scalar slots.
use crate::{Inputs, Sample};
use serde_json::Value;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
#[repr(usize)]
pub(super) enum Role {
    Pressure,
    Setpoint,
    FanSpeed,
    FanStatus,
    State,
    Sensor,
    ModeChanged,
}
impl Role {
    fn parse(name: &str) -> Result<Self, String> {
        match name {
            "discharge_air_static_pressure" => Ok(Self::Pressure),
            "discharge_air_static_pressure_setpoint" => Ok(Self::Setpoint),
            "supply_fan_speed_command" => Ok(Self::FanSpeed),
            "supply_fan_operating_status" => Ok(Self::FanStatus),
            "operating_state" => Ok(Self::State),
            "sensor_value" => Ok(Self::Sensor),
            "zone_group_mode_last_changed_at" => Ok(Self::ModeChanged),
            _ => Err(format!("Unsupported role binding: {name}")),
        }
    }
}
struct Required {
    name: String,
    role: Role,
    allowed: Option<Vec<f64>>,
}
pub(super) struct Bindings {
    required: Vec<Required>,
    mask: u8,
    pub mode: Option<Role>,
}
/// Copy values keep missing evidence frozen when a held control event advances time.
#[derive(Clone, Copy)]
pub(super) struct Row {
    pub timestamp: f64,
    values: [f64; 7],
    present: u8,
}
impl Row {
    pub fn held_at(self, timestamp: f64) -> Self {
        Self { timestamp, ..self }
    }
    pub fn get(self, role: Role) -> Option<f64> {
        (self.present & (1 << role as usize) != 0).then_some(self.values[role as usize])
    }
    pub fn proof(self) -> Option<bool> {
        self.get(Role::FanStatus).map(|value| value > 0.05)
    }
}
pub(crate) struct Columns<'a> {
    values: [Option<&'a [Option<f64>]>; 7],
}
impl Columns<'_> {
    pub(super) fn row(&self, timestamp: f64, index: usize) -> Row {
        Row {
            timestamp,
            values: std::array::from_fn(|slot| {
                self.values[slot]
                    .and_then(|column| column[index])
                    .unwrap_or(f64::NAN)
            }),
            present: 0,
        }
    }
}
impl Bindings {
    pub fn new(card: &Value) -> Result<Self, String> {
        let mut required = vec![];
        let mut mask = 0;
        for definition in card["roles"]["required"]
            .as_array()
            .ok_or("Missing required roles")?
        {
            let name = definition["name"].as_str().ok_or("Invalid role name")?;
            let role = Role::parse(name)?;
            mask |= 1 << role as usize;
            let allowed = definition["allowedValues"]
                .as_array()
                .map(|values| {
                    values
                        .iter()
                        .map(|value| {
                            value
                                .as_f64()
                                .ok_or_else(|| format!("Invalid whitelist: {name}"))
                        })
                        .collect::<Result<Vec<_>, _>>()
                })
                .transpose()?;
            required.push(Required {
                name: name.into(),
                role,
                allowed,
            });
        }
        let mode = card["pipeline"]["modeChangeSuppression"]["lastChangedRole"]
            .as_str()
            .map(Role::parse)
            .transpose()?;
        if mode.is_some_and(|role| mask & (1 << role as usize) == 0) {
            return Err("Mode timestamp must be a required role".into());
        }
        Ok(Self {
            required,
            mask,
            mode,
        })
    }
    pub fn columns<'a>(&self, inputs: &'a Inputs) -> Result<Columns<'a>, String> {
        for required in &self.required {
            if !inputs.columns.contains_key(&required.name) {
                return Err(format!("Missing required column: {}", required.name));
            }
        }
        if inputs
            .columns
            .values()
            .any(|column| column.len() != inputs.timestamps.len())
        {
            return Err("Unequal column lengths".into());
        }
        let mut values = [None; 7];
        for required in &self.required {
            values[required.role as usize] = Some(inputs.columns[&required.name].as_slice());
        }
        Ok(Columns { values })
    }
    pub fn sample(&self, sample: &Sample) -> Row {
        let mut values = [f64::NAN; 7];
        for required in &self.required {
            values[required.role as usize] = sample
                .values
                .get(&required.name)
                .copied()
                .flatten()
                .unwrap_or(f64::NAN);
        }
        Row {
            timestamp: sample.timestamp,
            values,
            present: 0,
        }
    }
    pub fn normalize(&self, mut row: Row) -> Row {
        for required in &self.required {
            let value = &mut row.values[required.role as usize];
            if !value.is_finite()
                || required
                    .allowed
                    .as_ref()
                    .is_some_and(|allowed| !allowed.contains(value))
            {
                *value = f64::NAN;
            }
        }
        if let Some(role) = self.mode {
            if row.values[role as usize] > row.timestamp {
                row.values[role as usize] = f64::NAN;
            }
        }
        row.present = row
            .values
            .iter()
            .enumerate()
            .fold(0, |mask, (slot, value)| {
                mask | if value.is_finite() { 1 << slot } else { 0 }
            });
        row
    }
    pub fn complete(&self, row: Row) -> bool {
        row.present & self.mask == self.mask
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn unknown_declared_role_is_an_error_not_an_unbound_slot() {
        let mut card = crate::metadata_ref()[0].clone();
        card["roles"]["required"][0]["name"] = "unsupported_signal".into();
        assert!(Bindings::new(&card)
            .err()
            .unwrap()
            .contains("Unsupported role binding"));
    }
}
