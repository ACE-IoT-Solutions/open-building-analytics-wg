//! Independent measurement windows and optional state gating, separate from legacy kernels.
//! Startup, mode-change and commissioning suppression are not integrated in this module yet.
mod plan;
mod window;
use crate::{Inputs, RuleOutput, SampleOutput, Summary, Timeline};
pub use plan::{FanProof, Plan, ProofSource, StageConfig, StateGate, WindowSpec};
use std::collections::BTreeMap;
use window::Window;

/// Borrowed indexed operands supplied to a handwritten predicate, without AST execution.
pub struct Operands<'a> {
    /// Normalized original current values in compiled role order.
    pub current: &'a [Option<f64>],
    /// Independent means for window roles, current values for other roles.
    pub processed: &'a [Option<f64>],
}
#[derive(Clone, Copy, PartialEq)]
enum Eligibility {
    Supported,
    Unsupported,
    Unknown,
}
#[derive(Clone, Copy)]
struct Previous {
    timestamp: f64,
    proof: Option<bool>,
    eligibility: Eligibility,
    raw: Option<bool>,
    confirmed: Option<bool>,
}
#[derive(Clone, Default)]
struct Series {
    timestamps: Vec<f64>,
    raw: Vec<Option<bool>>,
    confirmed: Vec<Option<bool>>,
    means: Vec<Vec<Option<f64>>>,
}
impl Series {
    fn output(self, plan: &Plan, summary: Summary) -> RuleOutput {
        let diagnostics: BTreeMap<_, _> = plan
            .config
            .windows
            .iter()
            .map(|window| window.diagnostic.clone())
            .zip(self.means)
            .collect();
        RuleOutput {
            timeline: Timeline {
                timestamps: self.timestamps,
                raw: self.raw.clone(),
                confirmed: self.confirmed.clone(),
            },
            raw: self.raw,
            confirmed: self.confirmed,
            diagnostics,
            summary,
        }
    }
}
/// Streaming fold shared by borrowed-column batch evaluation and indexed native observations.
/// Output series grow with observations; elapsed window retention does not bound output memory.
pub struct State<F> {
    plan: Plan,
    predicate: F,
    banks: Vec<Window>,
    current: Vec<Option<f64>>,
    processed: Vec<Option<f64>>,
    previous: Option<Previous>,
    true_since: Option<f64>,
    series: Series,
    all_off: bool,
    unsupported: f64,
    unknown_proof: f64,
    active: f64,
    covered: f64,
    fault: f64,
}
impl<F: Fn(&Operands<'_>) -> Option<bool>> State<F> {
    /// Create a fold from a validated compiled plan and a handwritten predicate callback.
    pub fn new(plan: Plan, predicate: F) -> Self {
        let count = plan.names.len();
        let windows = plan.config.windows.len();
        Self {
            banks: plan
                .config
                .windows
                .iter()
                .map(|window| Window::new(window.seconds))
                .collect(),
            plan,
            predicate,
            current: vec![None; count],
            processed: vec![None; count],
            previous: None,
            true_since: None,
            series: Series {
                means: vec![vec![]; windows],
                ..Series::default()
            },
            all_off: true,
            unsupported: 0.,
            unknown_proof: 0.,
            active: 0.,
            covered: 0.,
            fault: 0.,
        }
    }
    fn reset(&mut self) {
        for bank in &mut self.banks {
            bank.clear();
        }
        self.true_since = None;
    }
    /// Append an original observation in `Plan::roles()` order; malformed rows do not mutate state.
    pub fn step(&mut self, timestamp: f64, values: &[Option<f64>]) -> Result<SampleOutput, String> {
        if values.len() != self.current.len() {
            return Err("Unequal stage row width".into());
        }
        if !timestamp.is_finite() || self.previous.is_some_and(|p| timestamp <= p.timestamp) {
            return Err("Stage timestamps must be finite and strictly increasing".into());
        }
        if let Some(previous) = self.previous {
            let dt = timestamp - previous.timestamp;
            if dt > self.plan.config.max_gap_seconds {
                self.reset();
            } else {
                match previous.proof {
                    None => self.unknown_proof += dt,
                    Some(false) => {}
                    Some(true) if previous.eligibility == Eligibility::Unsupported => {
                        self.unsupported += dt
                    }
                    Some(true) => {
                        self.active += dt;
                        if previous.raw.is_some() {
                            self.covered += dt;
                        }
                        if previous.confirmed == Some(true) {
                            self.fault += dt;
                        }
                    }
                }
            }
        }
        for (target, value) in self.current.iter_mut().zip(values) {
            *target = value.filter(|v| v.is_finite());
        }
        self.processed.copy_from_slice(&self.current);
        let proof = self.current[self.plan.proof]
            .filter(|v| {
                !matches!(self.plan.config.fan.source, ProofSource::Command)
                    || (0. ..=100.).contains(v)
            })
            .map(|v| v > self.plan.config.fan.threshold);
        self.all_off &= proof == Some(false);
        let eligibility =
            self.plan
                .gate
                .map_or(Eligibility::Supported, |(role, allowed)| {
                    match self.current[role] {
                        Some(state) if (1. ..=5.).contains(&state) && state.fract() == 0. => {
                            if allowed & (1 << state as u8) != 0 {
                                Eligibility::Supported
                            } else {
                                Eligibility::Unsupported
                            }
                        }
                        _ => Eligibility::Unknown,
                    }
                });
        if proof != Some(true) {
            self.reset();
        }
        for (index, (bank, role)) in self.banks.iter_mut().zip(&self.plan.windows).enumerate() {
            let mean = if proof == Some(true) {
                bank.observe(timestamp, self.current[*role])
            } else {
                None
            };
            self.processed[*role] = mean;
            self.series.means[index].push(mean);
        }
        let raw = if proof == Some(true)
            && eligibility == Eligibility::Supported
            && self
                .plan
                .required
                .iter()
                .all(|role| self.current[*role].is_some() && self.processed[*role].is_some())
        {
            (self.predicate)(&Operands {
                current: &self.current,
                processed: &self.processed,
            })
        } else {
            None
        };
        let confirmed = match raw {
            Some(true) => {
                let start = *self.true_since.get_or_insert(timestamp);
                Some(timestamp - start >= self.plan.config.confirmation_seconds)
            }
            other => {
                self.true_since = None;
                other
            }
        };
        self.series.timestamps.push(timestamp);
        self.series.raw.push(raw);
        self.series.confirmed.push(confirmed);
        self.previous = Some(Previous {
            timestamp,
            proof,
            eligibility,
            raw,
            confirmed,
        });
        Ok(SampleOutput { raw, confirmed })
    }
    fn summary(&self) -> Summary {
        let (status, reason) = if self.series.raw.is_empty() {
            ("not_assessed", Some("no_data"))
        } else if self.all_off {
            ("not_applicable", Some("equipment_off"))
        } else if self.plan.gate.is_some()
            && self.unsupported > 0.
            && self.active == 0.
            && self.unknown_proof == 0.
        {
            ("not_applicable", Some("operating_state_not_applicable"))
        } else if self.active == 0. {
            ("not_assessed", Some("no_active_time"))
        } else if self.covered == 0. {
            ("not_assessed", Some("no_coverage"))
        } else if self.covered / self.active < self.plan.config.coverage_floor {
            ("not_assessed", Some("insufficient_coverage"))
        } else if self.fault > 0. {
            ("fault", None)
        } else {
            ("pass", None)
        };
        Summary {
            status: status.into(),
            reason: reason.map(String::from),
            fault_seconds: if reason == Some("insufficient_coverage") {
                0.
            } else {
                self.fault
            },
            covered_seconds: self.covered,
            active_seconds: self.active,
        }
    }
    /// Read an owned repeatable snapshot; the final observation holds zero forward duration.
    pub fn finish(&self) -> RuleOutput {
        self.series.clone().output(&self.plan, self.summary())
    }
    /// Consume the fold's output buffers rather than cloning its snapshot buffers.
    pub fn into_output(self) -> RuleOutput {
        let summary = self.summary();
        self.series.output(&self.plan, summary)
    }
}
/// Bind batch columns once and fold the same indexed streaming step without per-row maps.
pub fn evaluate<F: Fn(&Operands<'_>) -> Option<bool>>(
    plan: Plan,
    inputs: &Inputs,
    predicate: F,
) -> Result<RuleOutput, String> {
    let columns: Vec<_> = plan
        .names
        .iter()
        .map(|name| {
            inputs
                .columns
                .get(name)
                .map(Vec::as_slice)
                .ok_or_else(|| format!("Missing stage column: {name}"))
        })
        .collect::<Result<_, _>>()?;
    if inputs
        .columns
        .values()
        .any(|values| values.len() != inputs.timestamps.len())
    {
        return Err("Unequal stage column lengths".into());
    }
    let mut row = vec![None; columns.len()];
    let mut state = State::new(plan, predicate);
    for (index, timestamp) in inputs.timestamps.iter().enumerate() {
        for (value, column) in row.iter_mut().zip(&columns) {
            *value = column[index];
        }
        state.step(*timestamp, &row)?;
    }
    Ok(state.into_output())
}
