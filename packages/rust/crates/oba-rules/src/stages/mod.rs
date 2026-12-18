//! Independent measurement windows and optional state gating, separate from legacy kernels.
//! Optional startup, mode-change and bounded commissioning controls share the same fold.
mod events;
mod kernel;
mod plan;
mod window;
use crate::{Inputs, RuleOutput, SampleOutput, Summary, Timeline};
pub use kernel::Kernel;
pub use plan::{
    FanProof, ModeChange, Plan, ProofSource, StageConfig, Startup, StateGate, TestMode, WindowSpec,
};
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
    timeline_raw: Vec<Option<bool>>,
    timeline_confirmed: Vec<Option<bool>>,
    mode: Option<Vec<Option<f64>>>,
    test: Option<Vec<Option<f64>>>,
    computed: Vec<(&'static str, Vec<Option<f64>>)>,
}
impl Series {
    fn output(self, plan: &Plan, summary: Summary) -> RuleOutput {
        let mut diagnostics: BTreeMap<_, _> = plan
            .config
            .windows
            .iter()
            .map(|window| window.diagnostic.clone())
            .zip(self.means)
            .collect();
        for (name, values) in [("modeSuppressed", self.mode), ("testModeActive", self.test)] {
            if let Some(values) = values {
                diagnostics.insert(name.into(), values);
            }
        }
        diagnostics.extend(
            self.computed
                .into_iter()
                .map(|(name, values)| (name.into(), values)),
        );
        RuleOutput {
            profile_id: None,
            source_summary: None,
            source_execution: None,
            timeline: Timeline {
                timestamps: self.timestamps,
                raw: self.timeline_raw,
                confirmed: self.timeline_confirmed,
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
    running_since: Option<f64>,
    series: Series,
    all_off: bool,
    unsupported: f64,
    unknown_proof: f64,
    active: f64,
    covered: f64,
    fault: f64,
}
impl<F: FnMut(&Operands<'_>) -> Option<bool>> State<F> {
    /// Retained closure API: callbacks have no additional diagnostic names.
    pub fn new(plan: Plan, predicate: F) -> Self {
        Self::build(plan, predicate)
    }
}
impl<F: Kernel> State<F> {
    /// Indexed streaming role order from the compiled plan.
    pub fn roles(&self) -> &[String] {
        self.plan.roles()
    }
    /// Compile a native kernel, rejecting ambiguous diagnostic names before processing rows.
    pub fn with_kernel(plan: Plan, predicate: F) -> Result<Self, String> {
        kernel::validate(&plan, predicate.diagnostic_names())?;
        Ok(Self::build(plan, predicate))
    }
    fn build(plan: Plan, predicate: F) -> Self {
        let count = plan.names.len();
        let windows = plan.config.windows.len();
        let mode = plan.config.mode_change.is_some().then(Vec::new);
        let test = plan.config.test_mode.is_some().then(Vec::new);
        let computed = predicate
            .diagnostic_names()
            .iter()
            .map(|name| (*name, vec![]))
            .collect();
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
            running_since: None,
            series: Series {
                means: vec![vec![]; windows],
                mode,
                test,
                computed,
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
        self.running_since = None;
    }
    /// Append an original observation in `Plan::roles()` order; malformed rows do not mutate state.
    pub fn step(&mut self, timestamp: f64, values: &[Option<f64>]) -> Result<SampleOutput, String> {
        self.step_typed(timestamp, values)
            .map_err(|error| error.message().into())
    }
    pub(crate) fn reserve_steps(
        &mut self,
        count: usize,
        timeline: usize,
    ) -> Result<(), std::collections::TryReserveError> {
        for bank in &mut self.banks {
            bank.try_reserve_steps(timeline)?;
        }
        self.series.raw.try_reserve_exact(count)?;
        self.series.confirmed.try_reserve_exact(count)?;
        self.series.timestamps.try_reserve_exact(timeline)?;
        self.series.timeline_raw.try_reserve_exact(timeline)?;
        self.series.timeline_confirmed.try_reserve_exact(timeline)?;
        for series in &mut self.series.means {
            series.try_reserve_exact(count)?;
        }
        for series in [&mut self.series.mode, &mut self.series.test]
            .into_iter()
            .flatten()
        {
            series.try_reserve_exact(count)?;
        }
        for (_, series) in &mut self.series.computed {
            series.try_reserve_exact(count)?;
        }
        Ok(())
    }
    pub(crate) fn step_typed(
        &mut self,
        timestamp: f64,
        values: &[Option<f64>],
    ) -> Result<SampleOutput, crate::prepared::FoldError> {
        if values.len() != self.current.len() {
            return Err(crate::prepared::FoldError::StageWidth);
        }
        if !timestamp.is_finite() || self.previous.is_some_and(|p| timestamp <= p.timestamp) {
            return Err(crate::prepared::FoldError::StageTime);
        }
        if let Some(previous) = self.previous {
            if timestamp - previous.timestamp <= self.plan.config.max_gap_seconds {
                let changed = self.plan.mode.and_then(|role| self.current[role]);
                let (events, count) =
                    events::between(&self.plan, previous.timestamp, timestamp, changed);
                for time in &events[..count] {
                    self.advance(*time, false);
                }
            }
        }
        for (target, value) in self.current.iter_mut().zip(values) {
            *target = value.filter(|v| v.is_finite());
        }
        if let Some(role) = self.plan.mode {
            if self.current[role].is_some_and(|changed| changed > timestamp) {
                self.current[role] = None;
            }
        }
        Ok(self.advance(timestamp, true))
    }
    fn advance(&mut self, timestamp: f64, record: bool) -> SampleOutput {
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
        self.processed.copy_from_slice(&self.current);
        let proof = self.current[self.plan.proof]
            .filter(|v| {
                !matches!(self.plan.config.fan.source, ProofSource::Command)
                    || (0. ..=100.).contains(v)
            })
            .map(|v| v > self.plan.config.fan.threshold);
        if record {
            self.all_off &= proof == Some(false);
        }
        let testing = self.plan.config.test_mode.is_some_and(|t| {
            t.started_at >= 0.
                && timestamp >= t.started_at
                && timestamp < t.started_at + t.duration_seconds
        });
        let suppressed = self.plan.mode.map_or(Some(false), |role| {
            self.current[role].map(|changed| {
                timestamp - changed < self.plan.config.mode_change.as_ref().unwrap().seconds
            })
        });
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
        } else {
            self.running_since.get_or_insert(timestamp);
        }
        for (index, (bank, role)) in self.banks.iter_mut().zip(&self.plan.windows).enumerate() {
            let mean = if proof == Some(true) {
                bank.observe(timestamp, self.current[*role])
            } else {
                None
            };
            self.processed[*role] = mean;
            if record {
                self.series.means[index].push(mean);
            }
        }
        self.predicate.clear_diagnostics();
        let raw = if proof == Some(true)
            && self.running_since.is_some_and(|start| {
                timestamp - start >= self.plan.config.startup.map_or(0., |s| s.seconds)
            })
            && (testing || suppressed == Some(false))
            && eligibility == Eligibility::Supported
            && self
                .plan
                .required
                .iter()
                .all(|role| self.current[*role].is_some() && self.processed[*role].is_some())
        {
            self.predicate.evaluate(&Operands {
                current: &self.current,
                processed: &self.processed,
            })
        } else {
            None
        };
        let confirmed = match raw {
            Some(true) => {
                let start = *self.true_since.get_or_insert(timestamp);
                Some(testing || timestamp - start >= self.plan.config.confirmation_seconds)
            }
            other => {
                self.true_since = None;
                other
            }
        };
        self.series.timestamps.push(timestamp);
        self.series.timeline_raw.push(raw);
        self.series.timeline_confirmed.push(confirmed);
        if record {
            for (index, (_, series)) in self.series.computed.iter_mut().enumerate() {
                series.push(self.predicate.diagnostic_value(index));
            }
            self.series.raw.push(raw);
            self.series.confirmed.push(confirmed);
            if let Some(series) = &mut self.series.mode {
                series.push(suppressed.map(|s| if s { 1. } else { 0. }));
            }
            if let Some(series) = &mut self.series.test {
                series.push(Some(if testing { 1. } else { 0. }));
            }
        }
        self.previous = Some(Previous {
            timestamp,
            proof,
            eligibility,
            raw,
            confirmed,
        });
        SampleOutput { raw, confirmed }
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
    /// Consume this fold by evaluating aligned borrowed batch columns through the same step.
    pub fn evaluate(mut self, inputs: &Inputs) -> Result<RuleOutput, String> {
        let columns: Vec<_> = self
            .plan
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
        for (index, timestamp) in inputs.timestamps.iter().enumerate() {
            for (value, column) in row.iter_mut().zip(&columns) {
                *value = column[index];
            }
            self.step(*timestamp, &row)?;
        }
        Ok(self.into_output())
    }
}
/// Bind batch columns once and fold the same indexed streaming step without per-row maps.
pub fn evaluate<F: Fn(&Operands<'_>) -> Option<bool>>(
    plan: Plan,
    inputs: &Inputs,
    predicate: F,
) -> Result<RuleOutput, String> {
    State::new(plan, predicate).evaluate(inputs)
}
