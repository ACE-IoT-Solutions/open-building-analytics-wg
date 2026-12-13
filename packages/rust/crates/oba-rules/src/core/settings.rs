//! Validate metadata once and compile parameter bindings to numeric fields.
use crate::Params;
use serde_json::Value;
#[derive(Clone, Copy)]
pub(super) enum Kind {
    Pressure,
    Transitions,
    Flatline,
}
impl Kind {
    pub fn parse(id: &str) -> Result<Self, String> {
        match id {
            "g36.mzvav.fc01" => Ok(Self::Pressure),
            "g36.mzvav.fc04" => Ok(Self::Transitions),
            "oba.sensor.flatline" => Ok(Self::Flatline),
            _ => Err(format!("Unsupported native rule: {id}")),
        }
    }
    pub fn primary_name(self) -> &'static str {
        match self {
            Self::Pressure => "averagedPressure",
            Self::Transitions => "transitionCount",
            Self::Flatline => "rollingRange",
        }
    }
}
#[derive(Clone, Copy)]
pub(super) struct Settings {
    pub kind: Kind,
    pub max_gap: f64,
    pub holdoff: f64,
    pub confirmation: f64,
    pub coverage: f64,
    pub window: f64,
    pub pressure_error: f64,
    pub full_load: f64,
    pub speed_error: f64,
    pub maximum_transitions: f64,
    pub range_tolerance: f64,
    pub mode_delay: Option<f64>,
    pub test: Option<(f64, f64)>,
}
impl Settings {
    pub fn new(id: &str, card: &Value, overrides: &Params) -> Result<Self, String> {
        let kind = Kind::parse(id)?;
        let mut parameters = Params::new();
        for definition in card["parameters"].as_array().ok_or("Missing parameters")? {
            let name = definition["name"]
                .as_str()
                .ok_or("Invalid parameter name")?;
            let value = overrides
                .get(name)
                .copied()
                .or_else(|| definition["default"].as_f64())
                .ok_or_else(|| format!("Missing default: {name}"))?;
            if !value.is_finite()
                || value < definition["min"].as_f64().ok_or("Invalid lower bound")?
                || value > definition["max"].as_f64().ok_or("Invalid upper bound")?
            {
                return Err(format!("Invalid parameter: {name}"));
            }
            parameters.insert(name.into(), value);
        }
        for name in overrides.keys() {
            if !parameters.contains_key(name) {
                return Err(format!("Unknown parameter: {name}"));
            }
        }
        let get = |name: &str| {
            parameters
                .get(name)
                .copied()
                .ok_or_else(|| format!("Unknown parameter binding: {name}"))
        };
        let stage = |name: &str, field: &str| -> Result<f64, String> {
            let key = card["pipeline"][name][field]
                .as_str()
                .ok_or_else(|| format!("Missing stage binding: {name}.{field}"))?;
            get(key)
        };
        let mode_delay = card["pipeline"]
            .get("modeChangeSuppression")
            .map(|_| stage("modeChangeSuppression", "secondsParameter"))
            .transpose()?;
        let test = card["pipeline"]
            .get("testMode")
            .map(|_| {
                Ok::<_, String>((
                    stage("testMode", "startedAtParameter")?,
                    stage("testMode", "durationParameter")?,
                ))
            })
            .transpose()?;
        let (pressure_error, full_load, speed_error, maximum_transitions, range_tolerance) =
            match kind {
                Kind::Pressure => (
                    get("pressureError")?,
                    get("fullLoadThreshold")?,
                    get("fanSpeedError")?,
                    0.,
                    0.,
                ),
                Kind::Transitions => (0., 0., 0., get("maxTransitions")?, 0.),
                Kind::Flatline => (0., 0., 0., 0., get("rangeTolerance")?),
            };
        let window = match kind {
            Kind::Pressure => stage("smoothing", "secondsParameter")?,
            _ => get("windowSeconds")?,
        };
        Ok(Self {
            kind,
            max_gap: stage("maxGap", "secondsParameter")?,
            holdoff: stage("holdoff", "secondsParameter")?,
            confirmation: stage("confirmation", "secondsParameter")?,
            coverage: stage("coverageFloor", "fractionParameter")?,
            window,
            pressure_error,
            full_load,
            speed_error,
            maximum_transitions,
            range_tolerance,
            mode_delay,
            test,
        })
    }
    pub fn testing(self, timestamp: f64) -> bool {
        self.test.is_some_and(|(start, duration)| {
            start >= 0. && timestamp >= start && timestamp < start + duration
        })
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn unknown_stage_parameter_is_an_error_not_a_zero_default() {
        let mut card = crate::metadata_ref()
            .iter()
            .find(|card| card["id"] == "g36.mzvav.fc01")
            .unwrap()
            .clone();
        card["pipeline"]["confirmation"]["secondsParameter"] = "undeclared_delay".into();
        assert!(Settings::new("g36.mzvav.fc01", &card, &Params::new())
            .err()
            .unwrap()
            .contains("Unknown parameter binding: undeclared_delay"));
    }
}
