//! Stateful elapsed-time stages shared by the handwritten native predicates.
use crate::{metadata_ref, rules, Params, RuleOutput, Sample, SampleOutput, Summary, Timeline};
use std::collections::BTreeMap;

// Every current rule windows one required scalar. Keep owned public Sample maps only for
// the previous input/timer hold; history needs no role names or per-observation map allocations.
#[derive(Clone, Copy)]
struct Observation {
    timestamp: f64,
    value: f64,
}

/// Streaming state. Each step accounts for the previous held-forward interval.
pub struct State {
    id: String,
    params: Params,
    required: Vec<String>,
    allowed: BTreeMap<String, Vec<f64>>,
    mode_role: Option<String>,
    history: Vec<Observation>,
    signal_role: &'static str,
    previous: Option<Sample>,
    previous_output: Option<SampleOutput>,
    running_since: Option<f64>,
    true_since: Option<f64>,
    raw: Vec<Option<bool>>,
    confirmed: Vec<Option<bool>>,
    diagnostics: BTreeMap<String, Vec<Option<f64>>>,
    timeline: Timeline,
    all_off: bool,
    active: f64,
    covered: f64,
    fault: f64,
}
impl State {
    /// Validate card-declared overrides and create an empty equipment evaluator.
    pub fn new(id: &str, overrides: &Params) -> Result<Self, String> {
        let card = metadata_ref()
            .iter()
            .find(|c| c["id"] == id)
            .ok_or_else(|| format!("Unknown rule: {id}"))?;
        let mut params = Params::new();
        for parameter in card["parameters"].as_array().unwrap() {
            let name = parameter["name"].as_str().unwrap();
            let value = overrides
                .get(name)
                .copied()
                .unwrap_or(parameter["default"].as_f64().unwrap());
            if !value.is_finite()
                || value < parameter["min"].as_f64().unwrap()
                || value > parameter["max"].as_f64().unwrap()
            {
                return Err(format!("Invalid parameter: {name}"));
            }
            params.insert(name.into(), value);
        }
        for name in overrides.keys() {
            if !params.contains_key(name) {
                return Err(format!("Unknown parameter: {name}"));
            }
        }
        let required = card["roles"]["required"]
            .as_array()
            .unwrap()
            .iter()
            .map(|r| r["name"].as_str().unwrap().into())
            .collect();
        let allowed = card["roles"]["required"]
            .as_array()
            .unwrap()
            .iter()
            .filter_map(|r| {
                r["allowedValues"].as_array().map(|values| {
                    (
                        r["name"].as_str().unwrap().to_string(),
                        values.iter().map(|v| v.as_f64().unwrap()).collect(),
                    )
                })
            })
            .collect();
        Ok(Self {
            id: id.into(),
            params,
            required,
            allowed,
            mode_role: card["pipeline"]["modeChangeSuppression"]["lastChangedRole"]
                .as_str()
                .map(String::from),
            history: vec![],
            signal_role: match id {
                "g36.mzvav.fc01" => "discharge_air_static_pressure",
                "g36.mzvav.fc04" => "operating_state",
                _ => "sensor_value",
            },
            previous: None,
            previous_output: None,
            running_since: None,
            true_since: None,
            raw: vec![],
            confirmed: vec![],
            diagnostics: {
                let mut map = BTreeMap::from([(
                    match id {
                        "g36.mzvav.fc01" => "averagedPressure",
                        "g36.mzvav.fc04" => "transitionCount",
                        _ => "rollingRange",
                    }
                    .into(),
                    vec![],
                )]);
                if id.starts_with("g36.") {
                    map.insert("modeSuppressed".into(), vec![]);
                    map.insert("testModeActive".into(), vec![]);
                }
                if id == "g36.mzvav.fc01" {
                    map.insert("rawInstant".into(), vec![]);
                }
                map
            },
            timeline: Timeline {
                timestamps: vec![],
                raw: vec![],
                confirmed: vec![],
            },
            all_off: true,
            active: 0.,
            covered: 0.,
            fault: 0.,
        })
    }
    pub(crate) fn validate_columns(&self, inputs: &crate::Inputs) -> Result<(), String> {
        for role in &self.required {
            if !inputs.columns.contains_key(role) {
                return Err(format!("Missing required column: {role}"));
            }
        }
        Ok(())
    }
    fn p(&self, name: &str) -> f64 {
        self.params[name]
    }
    fn value(row: &Sample, role: &str) -> Option<f64> {
        row.values
            .get(role)
            .copied()
            .flatten()
            .filter(|v| v.is_finite())
    }
    fn proof(row: &Sample) -> Option<bool> {
        Self::value(row, "supply_fan_operating_status").map(|v| v > 0.05)
    }
    fn test_active(&self, timestamp: f64) -> bool {
        self.params.get("testModeStartedAt").is_some_and(|start| {
            *start >= 0.
                && timestamp >= *start
                && timestamp < *start + self.p("testModeDurationSeconds")
        })
    }
    fn mode_suppressed(&self, sample: &Sample) -> Option<bool> {
        let Some(role) = &self.mode_role else {
            return Some(false);
        };
        Self::value(sample, role)
            .filter(|v| *v <= sample.timestamp)
            .map(|last| sample.timestamp - last < self.p("modeDelaySeconds"))
    }
    fn reset(&mut self) {
        self.history.clear();
        self.true_since = None;
        self.running_since = None;
    }
    /// Append one observation. Duplicate, decreasing or nonfinite times are errors.
    pub fn step(&mut self, mut sample: Sample) -> Result<SampleOutput, String> {
        if !sample.timestamp.is_finite() {
            return Err("Nonfinite timestamp".into());
        }
        if let Some(role) = &self.mode_role {
            if Self::value(&sample, role).is_some_and(|changed| changed > sample.timestamp) {
                sample.values.insert(role.clone(), None);
            }
        }
        if let Some(previous) = &self.previous {
            let elapsed = sample.timestamp - previous.timestamp;
            if elapsed <= 0. {
                return Err("Timestamps must strictly increase".into());
            }
            if elapsed <= self.p("maxGapSeconds") {
                let mut events = vec![];
                if let Some(start) = self
                    .params
                    .get("testModeStartedAt")
                    .filter(|start| **start >= 0.)
                {
                    events.extend([*start, *start + self.p("testModeDurationSeconds")]);
                }
                if let Some(role) = &self.mode_role {
                    if let Some(changed) =
                        Self::value(previous, role).filter(|changed| *changed <= previous.timestamp)
                    {
                        events.push(changed + self.p("modeDelaySeconds"));
                    }
                }
                events.retain(|event| *event > previous.timestamp && *event < sample.timestamp);
                events.sort_by(f64::total_cmp);
                events.dedup();
                if !events.is_empty() {
                    let values = previous.values.clone();
                    for timestamp in events {
                        self.advance(
                            Sample {
                                timestamp,
                                values: values.clone(),
                            },
                            false,
                        )?;
                    }
                }
            }
        }
        self.advance(sample, true)
    }
    fn advance(&mut self, sample: Sample, record: bool) -> Result<SampleOutput, String> {
        if !sample.timestamp.is_finite() {
            return Err("Nonfinite timestamp".into());
        }
        if let Some(previous) = &self.previous {
            let elapsed = sample.timestamp - previous.timestamp;
            if elapsed <= 0. {
                return Err("Timestamps must strictly increase".into());
            }
            if elapsed > self.p("maxGapSeconds") {
                self.reset();
            } else if Self::proof(previous) == Some(true) {
                self.active += elapsed;
                let output = self.previous_output.as_ref().unwrap();
                if output.raw.is_some() {
                    self.covered += elapsed;
                }
                if output.confirmed == Some(true) {
                    self.fault += elapsed;
                }
            }
        }
        let proof = Self::proof(&sample);
        self.all_off &= proof == Some(false);
        let mut raw = None;
        let mut diagnostic = None;
        let mut raw_instant = None;
        if proof != Some(true) {
            self.reset();
        } else {
            let start = *self.running_since.get_or_insert(sample.timestamp);
            let complete = self.required.iter().all(|r| {
                Self::value(&sample, r).is_some_and(|v| {
                    self.allowed.get(r).is_none_or(|values| values.contains(&v))
                        && (self.mode_role.as_ref() != Some(r) || v <= sample.timestamp)
                })
            });
            if !complete {
                self.history.clear();
            } else {
                self.history.push(Observation {
                    timestamp: sample.timestamp,
                    value: Self::value(&sample, self.signal_role).unwrap(),
                });
                let window = self
                    .params
                    .get("windowSeconds")
                    .copied()
                    .unwrap_or_else(|| self.params.get("smoothingSeconds").copied().unwrap_or(0.));
                let cutoff = sample.timestamp - window;
                let remove = self
                    .history
                    .iter()
                    .rposition(|row| row.timestamp <= cutoff)
                    .unwrap_or(0);
                if remove > 0 {
                    self.history.drain(..remove);
                }
                diagnostic = self.diagnostic(&sample);
                if self.id == "g36.mzvav.fc01" {
                    let get = |name| Self::value(&sample, name).unwrap();
                    raw_instant = Some(
                        if rules::g36::mzvav::fc01::predicate(
                            get("discharge_air_static_pressure"),
                            get("discharge_air_static_pressure_setpoint"),
                            get("supply_fan_speed_command"),
                            self.p("pressureError"),
                            self.p("fullLoadThreshold"),
                            self.p("fanSpeedError"),
                        ) {
                            1.
                        } else {
                            0.
                        },
                    );
                }

                if sample.timestamp - start >= self.p("holdoffSeconds")
                    && (self.test_active(sample.timestamp)
                        || self.mode_suppressed(&sample) == Some(false))
                {
                    raw = self.predicate(&sample);
                }
            }
        }
        let confirmed = match raw {
            None => {
                self.true_since = None;
                None
            }
            Some(false) => {
                self.true_since = None;
                Some(false)
            }
            Some(true) => {
                let start = *self.true_since.get_or_insert(sample.timestamp);
                Some(
                    self.test_active(sample.timestamp)
                        || sample.timestamp - start >= self.p("confirmationSeconds"),
                )
            }
        };
        self.timeline.timestamps.push(sample.timestamp);
        self.timeline.raw.push(raw);
        self.timeline.confirmed.push(confirmed);
        if record {
            let mode_suppressed = self
                .mode_suppressed(&sample)
                .map(|value| if value { 1. } else { 0. });
            let test_active = Some(if self.test_active(sample.timestamp) {
                1.
            } else {
                0.
            });
            for (name, values) in &mut self.diagnostics {
                values.push(if name == "modeSuppressed" {
                    mode_suppressed
                } else if name == "testModeActive" {
                    test_active
                } else if name == "rawInstant" {
                    raw_instant
                } else {
                    diagnostic
                });
            }
            self.raw.push(raw);
            self.confirmed.push(confirmed);
        }
        let output = SampleOutput { raw, confirmed };
        self.previous = Some(sample);
        self.previous_output = Some(output.clone());
        Ok(output)
    }
    fn diagnostic(&self, sample: &Sample) -> Option<f64> {
        match self.id.as_str() {
            "g36.mzvav.fc01" => self
                .window("discharge_air_static_pressure", self.p("smoothingSeconds"))
                .map(|x| x.0),
            "g36.mzvav.fc04" => {
                let window = self.p("windowSeconds");
                if self.history.first()?.timestamp > sample.timestamp - window {
                    return None;
                }
                Some(
                    self.history
                        .windows(2)
                        .filter(|pair| {
                            pair[1].timestamp > sample.timestamp - window
                                && pair[0].value != pair[1].value
                        })
                        .count() as f64,
                )
            }
            _ => self
                .window("sensor_value", self.p("windowSeconds"))
                .map(|(_, min, max)| max - min),
        }
    }
    fn predicate(&self, sample: &Sample) -> Option<bool> {
        let get = |r| Self::value(sample, r).unwrap();
        match self.id.as_str() {
            "g36.mzvav.fc01" => {
                let pressure = self
                    .window("discharge_air_static_pressure", self.p("smoothingSeconds"))?
                    .0;
                Some(rules::g36::mzvav::fc01::predicate(
                    pressure,
                    get("discharge_air_static_pressure_setpoint"),
                    get("supply_fan_speed_command"),
                    self.p("pressureError"),
                    self.p("fullLoadThreshold"),
                    self.p("fanSpeedError"),
                ))
            }
            "g36.mzvav.fc04" => {
                let window = self.p("windowSeconds");
                if self.history.first()?.timestamp > sample.timestamp - window {
                    return None;
                }
                let count = self
                    .history
                    .windows(2)
                    .filter(|pair| {
                        pair[1].timestamp > sample.timestamp - window
                            && pair[0].value != pair[1].value
                    })
                    .count();
                Some(rules::g36::mzvav::fc04::predicate(
                    count,
                    self.p("maxTransitions"),
                ))
            }
            "oba.sensor.flatline" => {
                let (_, minimum, maximum) = self.window("sensor_value", self.p("windowSeconds"))?;
                Some(rules::flatline::predicate(
                    minimum,
                    maximum,
                    self.p("rangeTolerance"),
                ))
            }
            _ => None,
        }
    }
    fn window(&self, role: &str, seconds: f64) -> Option<(f64, f64, f64)> {
        debug_assert_eq!(role, self.signal_role);
        let last = self.history.last()?;
        if seconds == 0. {
            let x = last.value;
            return Some((x, x, x));
        }
        let start = last.timestamp - seconds;
        if self.history.first()?.timestamp > start {
            return None;
        }
        let mut total = 0.;
        let mut minimum = f64::INFINITY;
        let mut maximum = f64::NEG_INFINITY;
        for pair in self.history.windows(2) {
            let overlap = pair[1].timestamp - pair[0].timestamp.max(start);
            if overlap > 0. {
                let value = pair[0].value;
                total += value * overlap;
                minimum = minimum.min(value);
                maximum = maximum.max(value);
            }
        }
        Some((total / seconds, minimum, maximum))
    }
    /// Finalize with no forward duration assigned to the last sample.
    pub fn finish(&self) -> RuleOutput {
        let (status, reason) = if self.raw.is_empty() {
            ("not_assessed", Some("no_data"))
        } else if self.all_off {
            ("not_applicable", Some("equipment_off"))
        } else if self.active == 0. {
            ("not_assessed", Some("no_active_time"))
        } else if self.covered == 0. {
            ("not_assessed", Some("no_coverage"))
        } else if self.covered / self.active < self.p("coverageFloor") {
            ("not_assessed", Some("insufficient_coverage"))
        } else if self.fault > 0. {
            ("fault", None)
        } else {
            ("pass", None)
        };
        RuleOutput {
            raw: self.raw.clone(),
            diagnostics: self.diagnostics.clone(),
            timeline: self.timeline.clone(),
            confirmed: self.confirmed.clone(),
            summary: Summary {
                status: status.into(),
                reason: reason.map(String::from),
                fault_seconds: if reason == Some("insufficient_coverage") {
                    0.
                } else {
                    self.fault
                },
                covered_seconds: self.covered,
                active_seconds: self.active,
            },
        }
    }
}
