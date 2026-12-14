//! Compile independent-window card bindings around handwritten air-temperature predicates.
use crate::{
    metadata_ref, rules,
    stages::{
        self, FanProof, ModeChange, Operands, Plan, ProofSource, StageConfig, Startup, StateGate,
        TestMode, WindowSpec,
    },
    Inputs, Params, RuleOutput, Sample, SampleOutput,
};
use serde_json::Value;

type Predicate = Box<dyn Fn(&Operands<'_>) -> Option<bool>>;
enum NativeKernel {
    Temperature(Predicate),
    Fraction(rules::g36::mzvav::fc06::ThermalFraction),
}
impl stages::Kernel for NativeKernel {
    fn evaluate(&mut self, values: &Operands<'_>) -> Option<bool> {
        match self {
            Self::Temperature(f) => f(values),
            Self::Fraction(f) => stages::Kernel::evaluate(f, values),
        }
    }
    fn diagnostic_names(&self) -> &'static [&'static str] {
        match self {
            Self::Temperature(_) => &[],
            Self::Fraction(f) => stages::Kernel::diagnostic_names(f),
        }
    }
    fn clear_diagnostics(&mut self) {
        if let Self::Fraction(f) = self {
            stages::Kernel::clear_diagnostics(f);
        }
    }
    fn diagnostic_value(&self, index: usize) -> Option<f64> {
        match self {
            Self::Temperature(_) => None,
            Self::Fraction(f) => stages::Kernel::diagnostic_value(f, index),
        }
    }
}
const MIXED: &str = "mixed_air_temperature";
const RETURNED: &str = "return_air_temperature";
const OUTDOOR: &str = "outdoor_air_temperature_reference";
const PROOF: &str = "supply_fan_operating_status";
const MODE: &str = "zone_group_mode_last_changed_at";
const SUPPLY: &str = "discharge_air_temperature";
const SUPPLY_SETPOINT: &str = "discharge_air_temperature_setpoint";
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
        if !matches!(
            id,
            "g36.mzvav.fc02"
                | "g36.mzvav.fc03"
                | "g36.mzvav.fc05"
                | "g36.mzvav.fc06"
                | "g36.mzvav.fc07"
                | "g36.mzvav.fc08"
                | "g36.mzvav.fc09"
        ) {
            return Err(format!("Unsupported independent rule: {id}"));
        }
        let heating = id == "g36.mzvav.fc05";
        let free_cooling_pair = id == "g36.mzvav.fc08";
        let free_cooling_outdoor = id == "g36.mzvav.fc09";
        let full_heating = id == "g36.mzvav.fc07";
        let fraction = id == "g36.mzvav.fc06";
        let measured: &[&str] = if free_cooling_outdoor {
            &[OUTDOOR]
        } else if full_heating {
            &[SUPPLY]
        } else if fraction {
            &[RETURNED, OUTDOOR]
        } else if heating || free_cooling_pair {
            &[SUPPLY, MIXED]
        } else {
            &[MIXED, RETURNED, OUTDOOR]
        };
        let supported_roles: &[&str] = if free_cooling_outdoor {
            &[OUTDOOR, SUPPLY_SETPOINT, STATE, PROOF, MODE]
        } else if full_heating {
            &[SUPPLY, SUPPLY_SETPOINT, HEATING_COMMAND, STATE, PROOF, MODE]
        } else if fraction {
            &[MIXED, RETURNED, OUTDOOR, MINIMUM, TOTAL, STATE, PROOF, MODE]
        } else if heating || free_cooling_pair {
            &[SUPPLY, MIXED, STATE, PROOF, MODE]
        } else {
            &[MIXED, RETURNED, OUTDOOR, PROOF, MODE]
        };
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
        let gate =
            if heating || fraction || full_heating || free_cooling_pair || free_cooling_outdoor {
                let allowed = if fraction {
                    vec![1, 4]
                } else if free_cooling_pair || free_cooling_outdoor {
                    vec![2]
                } else {
                    vec![1]
                };
                let gate = &card["pipeline"]["operatingStateGate"];
                if gate["role"] != STATE
                    || gate["allowedStates"] != serde_json::json!(allowed)
                    || !required.iter().any(|name| name == STATE)
                {
                    return Err("Independent rule requires its declared supplied-state gate".into());
                }
                Some(StateGate {
                    role: STATE.into(),
                    allowed,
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
        let kernel = if full_heating {
            let supply = plan.index(SUPPLY)?;
            let setpoint = plan.index(SUPPLY_SETPOINT)?;
            let command = plan.index(HEATING_COMMAND)?;
            let error = get("supplyAirError")?;
            let threshold = get("fullHeatingCommand")?;
            NativeKernel::Temperature(Box::new(move |values| {
                rules::g36::mzvav::fc07::predicate(
                    values.processed[supply]?,
                    values.current[setpoint]?,
                    values.current[command]?,
                    error,
                    threshold,
                )
            }))
        } else if free_cooling_outdoor {
            let outdoor = plan.index(OUTDOOR)?;
            let setpoint = plan.index(SUPPLY_SETPOINT)?;
            let outdoor_error = get("outdoorAirError")?;
            let fan_rise = get("supplyFanTemperatureRise")?;
            let supply_error = get("supplyAirError")?;
            NativeKernel::Temperature(Box::new(move |values| {
                Some(rules::g36::mzvav::fc09::predicate(
                    values.processed[outdoor]?,
                    values.current[setpoint]?,
                    outdoor_error,
                    fan_rise,
                    supply_error,
                ))
            }))
        } else if fraction {
            NativeKernel::Fraction(rules::g36::mzvav::fc06::ThermalFraction::new(
                &plan,
                get("minimumTemperatureSeparation")?,
                get("outdoorAirFractionError")?,
            )?)
        } else {
            let mixed = plan.index(MIXED)?;
            let mixed_error = get("mixedAirError")?;
            let predicate: Predicate = if heating {
                let supply = plan.index(SUPPLY)?;
                let supply_error = get("supplyAirError")?;
                let fan_rise = get("supplyFanTemperatureRise")?;
                Box::new(move |values| {
                    Some(rules::g36::mzvav::fc05::predicate(
                        values.processed[supply]?,
                        values.processed[mixed]?,
                        supply_error,
                        mixed_error,
                        fan_rise,
                    ))
                })
            } else if free_cooling_pair {
                let supply = plan.index(SUPPLY)?;
                let supply_error = get("supplyAirError")?;
                let fan_rise = get("supplyFanTemperatureRise")?;
                Box::new(move |values| {
                    rules::g36::mzvav::fc08::predicate(
                        values.processed[supply]?,
                        values.processed[mixed]?,
                        supply_error,
                        mixed_error,
                        fan_rise,
                    )
                })
            } else {
                let returned = plan.index(RETURNED)?;
                let outdoor = plan.index(OUTDOOR)?;
                let return_error = get("returnAirError")?;
                let outdoor_error = get("outdoorAirError")?;
                let low = id == "g36.mzvav.fc02";
                Box::new(move |values| {
                    let args = (
                        values.processed[mixed]?,
                        values.processed[returned]?,
                        values.processed[outdoor]?,
                    );
                    Some(if low {
                        rules::g36::mzvav::fc02::predicate(
                            args.0,
                            args.1,
                            args.2,
                            mixed_error,
                            return_error,
                            outdoor_error,
                        )
                    } else {
                        rules::g36::mzvav::fc03::predicate(
                            args.0,
                            args.1,
                            args.2,
                            mixed_error,
                            return_error,
                            outdoor_error,
                        )
                    })
                })
            };
            NativeKernel::Temperature(predicate)
        };
        let row = vec![None; plan.roles().len()];
        Ok(Self {
            fold: stages::State::with_kernel(plan, kernel)?,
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
