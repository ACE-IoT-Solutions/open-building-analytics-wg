//! Compile independent-window card bindings around handwritten air-temperature predicates.
use crate::{
    metadata_ref,
    stages::{
        self, FanProof, ModeChange, Plan, ProofSource, StageConfig, Startup, StateGate, TestMode,
        WindowSpec,
    },
    Inputs, Params, RuleOutput, Sample, SampleOutput,
};
use serde_json::Value;

mod kernel;
mod profile;
use kernel::NativeKernel;
use profile::RuleKind;
const MIXED: &str = "mixed_air_temperature";
const RETURNED: &str = "return_air_temperature";
const OUTDOOR: &str = "outdoor_air_temperature_reference";
const PROOF: &str = "supply_fan_operating_status";
const MODE: &str = "zone_group_mode_last_changed_at";
const SUPPLY: &str = "discharge_air_temperature";
const SUPPLY_SETPOINT: &str = "discharge_air_temperature_setpoint";
const COOLING_COMMAND: &str = "cooling_valve_position_command";
const COOLING_ENTERING: &str = "cooling_coil_entering_air_temperature_reference";
const COOLING_LEAVING: &str = "cooling_coil_leaving_air_temperature_reference";
const HEATING_ENTERING: &str = "heating_coil_entering_air_temperature_reference";
const HEATING_LEAVING: &str = "heating_coil_leaving_air_temperature_reference";
const HEATING_COMMAND: &str = "heating_valve_position_command";
const STATE: &str = "operating_state";
const MINIMUM: &str = "active_minimum_outdoor_air_volume_flow_rate_setpoint";
const TOTAL: &str = "air_handling_unit_total_air_volume_flow_rate";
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
        SUPPLY => Ok("averagedSupplyAirTemperature"),
        COOLING_ENTERING => Ok("averagedCoolingCoilEnteringAirTemperatureReference"),
        COOLING_LEAVING => Ok("averagedCoolingCoilLeavingAirTemperatureReference"),
        HEATING_ENTERING => Ok("averagedHeatingCoilEnteringAirTemperatureReference"),
        HEATING_LEAVING => Ok("averagedHeatingCoilLeavingAirTemperatureReference"),
        _ => Err(format!("Unsupported smoothed role: {role}")),
    }
}
/// Independent-window temperature-rule state; legacy kernels retain their original fold.
pub struct IndependentState {
    fold: stages::State<NativeKernel>,
    row: Vec<Option<f64>>,
}
/// Historical FC02/FC03 public name retained for source compatibility.
pub type MixedAirState = IndependentState;
impl IndependentState {
    /// Validate card parameters, role names and pipeline references, then compile the fold once.
    pub fn new(id: &str, overrides: &Params) -> Result<Self, String> {
        let kind = RuleKind::from_id(id)?;
        let measured = kind.measurements();
        let supported_roles = kind.required();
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
            if !supported_roles.contains(&name) {
                return Err(format!("Unsupported independent role: {name}"));
            }
            required.push(name.into());
        }
        let mut windows = vec![];
        for window in card["pipeline"]["smoothing"]["windows"]
            .as_array()
            .ok_or("Missing independent windows")?
        {
            let role = window["role"].as_str().ok_or("Invalid window role")?;
            if !measured.contains(&role) {
                return Err(format!("Unexpected measurement binding: {role}"));
            }
            windows.push(WindowSpec {
                role: role.into(),
                seconds: get(window["secondsParameter"]
                    .as_str()
                    .ok_or("Missing window parameter")?)?,
                diagnostic: diagnostic(role)?.into(),
            });
        }
        for name in measured {
            if !windows.iter().any(|w| &w.role == name)
                || !required.iter().any(|r: &String| r == name)
            {
                return Err(format!("Missing mixed-air measurement binding: {name}"));
            }
        }
        let gate = if let Some(allowed) = kind.allowed_states() {
            let gate = &card["pipeline"]["operatingStateGate"];
            if gate["role"] != STATE
                || gate["allowedStates"] != serde_json::json!(allowed)
                || !required.iter().any(|name| name == STATE)
            {
                return Err("Independent rule requires its declared supplied-state gate".into());
            }
            Some(StateGate {
                role: STATE.into(),
                allowed: allowed.to_vec(),
            })
        } else {
            if card["pipeline"].get("operatingStateGate").is_some() {
                return Err("FC02/FC03 do not require an operating-state gate".into());
            }
            None
        };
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
            gate,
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
        let kernel = kernel::compile(kind, &plan, &get)?;
        let row = vec![None; plan.roles().len()];
        Ok(Self {
            fold: stages::State::with_kernel(plan, kernel)?,
            row,
        })
    }
    /// Append one role-named observation; missing scalars are unknown evidence.
    pub fn step(&mut self, sample: Sample) -> Result<SampleOutput, String> {
        self.step_ref(&sample)
            .map_err(|error| error.message().into())
    }
    pub(crate) fn reserve_steps(
        &mut self,
        count: usize,
        timeline: usize,
    ) -> Result<(), std::collections::TryReserveError> {
        self.fold.reserve_steps(count, timeline)
    }
    pub(crate) fn step_ref(
        &mut self,
        sample: &Sample,
    ) -> Result<SampleOutput, crate::prepared::FoldError> {
        for (target, name) in self.row.iter_mut().zip(self.fold.roles()) {
            *target = sample.values.get(name).copied().flatten();
        }
        self.fold.step_typed(sample.timestamp, &self.row)
    }
    /// Return an owned repeatable snapshot.
    pub fn finish(&self) -> RuleOutput {
        self.fold.finish()
    }
    pub(crate) fn evaluate(self, inputs: &Inputs) -> Result<RuleOutput, String> {
        self.fold.evaluate(inputs)
    }
}
