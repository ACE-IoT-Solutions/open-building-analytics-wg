//! Compile independent-window card bindings around handwritten mixed-air predicates.
use crate::{
    metadata_ref, rules,
    stages::{
        self, FanProof, ModeChange, Operands, Plan, ProofSource, StageConfig, Startup, TestMode,
        WindowSpec,
    },
    Inputs, Params, RuleOutput, Sample, SampleOutput,
};
use serde_json::Value;

type Predicate = Box<dyn Fn(&Operands<'_>) -> Option<bool>>;
const MIXED: &str = "mixed_air_temperature";
const RETURNED: &str = "return_air_temperature";
const OUTDOOR: &str = "outdoor_air_temperature_reference";
const PROOF: &str = "supply_fan_operating_status";
const MODE: &str = "zone_group_mode_last_changed_at";
fn parameters(card: &Value, overrides: &Params) -> Result<Params, String> {
    let mut result = Params::new();
    for definition in card["parameters"].as_array().ok_or("Missing parameters")? {
        let name = definition["name"]
            .as_str()
            .ok_or("Invalid parameter name")?;
        let value = overrides
            .get(name)
            .copied()
            .or_else(|| definition["default"].as_f64())
            .ok_or_else(|| format!("Missing default: {name}"))?;
        let min = definition["min"]
            .as_f64()
            .ok_or("Invalid parameter lower bound")?;
        let max = definition["max"]
            .as_f64()
            .ok_or("Invalid parameter upper bound")?;
        if !value.is_finite() || value < min || value > max {
            return Err(format!("Invalid parameter: {name}"));
        }
        result.insert(name.into(), value);
    }
    for name in overrides.keys() {
        if !result.contains_key(name) {
            return Err(format!("Unknown parameter: {name}"));
        }
    }
    Ok(result)
}
fn diagnostic(role: &str) -> Result<&'static str, String> {
    match role {
        MIXED => Ok("averagedMixedAirTemperature"),
        RETURNED => Ok("averagedReturnAirTemperature"),
        OUTDOOR => Ok("averagedOutdoorAirTemperature"),
        _ => Err(format!("Unsupported smoothed role: {role}")),
    }
}
/// New independent-window FC02/FC03 state; legacy kernels remain on their original fold.
pub struct MixedAirState {
    fold: stages::State<Predicate>,
    row: Vec<Option<f64>>,
}
impl MixedAirState {
    /// Validate card parameters, role names and pipeline references, then compile the fold once.
    pub fn new(id: &str, overrides: &Params) -> Result<Self, String> {
        if !matches!(id, "g36.mzvav.fc02" | "g36.mzvav.fc03") {
            return Err(format!("Unsupported mixed-air rule: {id}"));
        }
        let card = metadata_ref()
            .iter()
            .find(|card| card["id"] == id)
            .ok_or_else(|| format!("Unknown rule: {id}"))?;
        let params = parameters(card, overrides)?;
        let get = |name: &str| {
            params
                .get(name)
                .copied()
                .ok_or_else(|| format!("Unknown parameter binding: {name}"))
        };
        let stage = |name: &str, field: &str| -> Result<f64, String> {
            get(card["pipeline"][name][field]
                .as_str()
                .ok_or_else(|| format!("Missing stage binding: {name}.{field}"))?)
        };
        let mut required = vec![];
        for role in card["roles"]["required"]
            .as_array()
            .ok_or("Missing roles")?
        {
            let name = role["name"].as_str().ok_or("Invalid role name")?;
            if ![MIXED, RETURNED, OUTDOOR, PROOF, MODE].contains(&name) {
                return Err(format!("Unsupported mixed-air role: {name}"));
            }
            required.push(name.into());
        }
        let mut windows = vec![];
        for window in card["pipeline"]["smoothing"]["windows"]
            .as_array()
            .ok_or("Missing independent windows")?
        {
            let role = window["role"].as_str().ok_or("Invalid window role")?;
            windows.push(WindowSpec {
                role: role.into(),
                seconds: get(window["secondsParameter"]
                    .as_str()
                    .ok_or("Missing window parameter")?)?,
                diagnostic: diagnostic(role)?.into(),
            });
        }
        for name in [MIXED, RETURNED, OUTDOOR] {
            if !windows.iter().any(|w| w.role == name)
                || !required.iter().any(|r: &String| r == name)
            {
                return Err(format!("Missing mixed-air measurement binding: {name}"));
            }
        }
        if card["pipeline"].get("operatingStateGate").is_some() {
            return Err("Mixed-air rules do not require an operating-state gate".into());
        }
        let proof = card["pipeline"]["runProof"]["statusRole"]
            .as_str()
            .ok_or("Missing run proof role")?;
        let mode = card["pipeline"]["modeChangeSuppression"]["lastChangedRole"]
            .as_str()
            .ok_or("Missing mode timestamp role")?;
        if proof != PROOF
            || mode != MODE
            || !required.iter().any(|r| r == proof)
            || !required.iter().any(|r| r == mode)
        {
            return Err("Invalid mixed-air control role binding".into());
        }
        let config = StageConfig {
            fan: FanProof {
                role: proof.into(),
                source: ProofSource::Status,
                threshold: card["pipeline"]["runProof"]["threshold"]
                    .as_f64()
                    .ok_or("Missing proof threshold")?,
            },
            windows,
            gate: None,
            current_required: required,
            max_gap_seconds: stage("maxGap", "secondsParameter")?,
            confirmation_seconds: stage("confirmation", "secondsParameter")?,
            coverage_floor: stage("coverageFloor", "fractionParameter")?,
            startup: Some(Startup {
                seconds: stage("holdoff", "secondsParameter")?,
            }),
            mode_change: Some(ModeChange {
                last_changed_role: mode.into(),
                seconds: stage("modeChangeSuppression", "secondsParameter")?,
            }),
            test_mode: Some(TestMode {
                started_at: stage("testMode", "startedAtParameter")?,
                duration_seconds: stage("testMode", "durationParameter")?,
            }),
        };
        let plan = Plan::compile(config)?;
        let mixed = plan.index(MIXED)?;
        let returned = plan.index(RETURNED)?;
        let outdoor = plan.index(OUTDOOR)?;
        let errors = (
            get("mixedAirError")?,
            get("returnAirError")?,
            get("outdoorAirError")?,
        );
        let low = id == "g36.mzvav.fc02";
        let predicate: Predicate = Box::new(move |values| {
            let args = (
                values.processed[mixed]?,
                values.processed[returned]?,
                values.processed[outdoor]?,
            );
            Some(if low {
                rules::g36::mzvav::fc02::predicate(
                    args.0, args.1, args.2, errors.0, errors.1, errors.2,
                )
            } else {
                rules::g36::mzvav::fc03::predicate(
                    args.0, args.1, args.2, errors.0, errors.1, errors.2,
                )
            })
        });
        let row = vec![None; plan.roles().len()];
        Ok(Self {
            fold: stages::State::new(plan, predicate),
            row,
        })
    }
    /// Append one role-named observation; missing scalars are unknown evidence.
    pub fn step(&mut self, sample: Sample) -> Result<SampleOutput, String> {
        for (target, name) in self.row.iter_mut().zip(self.fold.roles()) {
            *target = sample.values.get(name).copied().flatten();
        }
        self.fold.step(sample.timestamp, &self.row)
    }
    /// Return an owned repeatable snapshot.
    pub fn finish(&self) -> RuleOutput {
        self.fold.finish()
    }
    pub(crate) fn evaluate(self, inputs: &Inputs) -> Result<RuleOutput, String> {
        self.fold.evaluate(inputs)
    }
}
