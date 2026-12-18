//! Shared normalized scalar fold for streaming samples and borrowed batch columns.
use crate::{metadata_ref, rules, Inputs, Params, RuleOutput, Sample, SampleOutput, Summary};
mod bindings;
mod events;
mod output;
mod settings;
use crate::prepared::FoldError;
use bindings::{Bindings, Columns, Role, Row};
use output::Buffers;
use settings::{Kind, Settings};
#[derive(Clone, Copy)]
struct Observation {
    timestamp: f64,
    value: f64,
}
#[derive(Clone, Copy)]
enum Processed {
    Pressure(Option<f64>),
    Transitions(Option<usize>),
    Range(Option<(f64, f64)>),
}
impl Processed {
    fn diagnostic(self) -> Option<f64> {
        match self {
            Self::Pressure(value) => value,
            Self::Transitions(value) => value.map(|count| count as f64),
            Self::Range(value) => value.map(|(min, max)| max - min),
        }
    }
}
/// Streaming state; batch and streaming adapters call the same normalized private step.
pub struct State {
    bindings: Bindings,
    settings: Settings,
    history: Vec<Observation>,
    signal: Role,
    previous: Option<Row>,
    previous_output: Option<SampleOutput>,
    running_since: Option<f64>,
    true_since: Option<f64>,
    buffers: Buffers,
    all_off: bool,
    active: f64,
    covered: f64,
    fault: f64,
}
impl State {
    /// Validate overrides and compile the card's role and parameter bindings once.
    pub fn new(id: &str, overrides: &Params) -> Result<Self, String> {
        crate::unitary_fcu::reject_generic(id)?;
        crate::unitary_szvav::reject_generic(id)?;
        crate::reset_trim::reject_generic(id)?;
        crate::schedule_runtime::reject_generic(id)?;
        let card = metadata_ref()
            .iter()
            .find(|card| card["id"] == id)
            .ok_or_else(|| format!("Unknown rule: {id}"))?;
        let settings = Settings::new(id, card, overrides)?;
        let bindings = Bindings::new(card)?;
        let signal = match settings.kind {
            Kind::Pressure => Role::Pressure,
            Kind::Transitions => Role::State,
            Kind::Flatline => Role::Sensor,
        };
        Ok(Self {
            bindings,
            settings,
            history: vec![],
            signal,
            previous: None,
            previous_output: None,
            running_since: None,
            true_since: None,
            buffers: Buffers::new(settings.kind),
            all_off: true,
            active: 0.,
            covered: 0.,
            fault: 0.,
        })
    }
    pub(crate) fn bind_columns<'a>(&mut self, inputs: &'a Inputs) -> Result<Columns<'a>, String> {
        let columns = self.bindings.columns(inputs)?;
        self.buffers.reserve(inputs.timestamps.len());
        Ok(columns)
    }
    pub(crate) fn step_column(
        &mut self,
        columns: &Columns<'_>,
        timestamp: f64,
        index: usize,
    ) -> Result<SampleOutput, String> {
        self.step_row(columns.row(timestamp, index))
    }
    /// Append one observation; missing scalars remain unknown and invalid times are errors.
    pub fn step(&mut self, sample: Sample) -> Result<SampleOutput, String> {
        self.step_ref(&sample)
            .map_err(|error| error.message().into())
    }
    pub(crate) fn step_ref(&mut self, sample: &Sample) -> Result<SampleOutput, FoldError> {
        self.step_row_typed(self.bindings.sample(sample))
    }
    pub(crate) fn reserve_steps(
        &mut self,
        count: usize,
        timeline: usize,
    ) -> Result<(), std::collections::TryReserveError> {
        self.history.try_reserve_exact(timeline)?;
        self.buffers.try_reserve_steps(count, timeline)
    }
    fn mode_suppressed(&self, row: Row) -> Option<bool> {
        match (self.bindings.mode, self.settings.mode_delay) {
            (Some(role), Some(delay)) => {
                row.get(role).map(|changed| row.timestamp - changed < delay)
            }
            _ => Some(false),
        }
    }
    fn reset(&mut self) {
        self.history.clear();
        self.true_since = None;
        self.running_since = None;
    }
    fn step_row(&mut self, row: Row) -> Result<SampleOutput, String> {
        self.step_row_typed(row)
            .map_err(|error| error.message().into())
    }
    fn step_row_typed(&mut self, row: Row) -> Result<SampleOutput, FoldError> {
        if !row.timestamp.is_finite() {
            return Err(FoldError::NonFinite);
        }
        let row = self.bindings.normalize(row);
        if let Some(previous) = self.previous {
            let elapsed = row.timestamp - previous.timestamp;
            if elapsed <= 0. {
                return Err(FoldError::NonIncreasing);
            }
            if elapsed <= self.settings.max_gap {
                let mode_expiry = self
                    .bindings
                    .mode
                    .and_then(|role| previous.get(role))
                    .zip(self.settings.mode_delay)
                    .map(|(changed, delay)| changed + delay);
                let (events, count) = events::between(
                    previous.timestamp,
                    row.timestamp,
                    self.settings.test,
                    mode_expiry,
                );
                for &timestamp in &events[..count] {
                    self.advance(previous.held_at(timestamp), false)?;
                }
            }
        }
        self.advance(row, true)
    }
    fn advance(&mut self, row: Row, record: bool) -> Result<SampleOutput, FoldError> {
        if let Some(previous) = self.previous {
            let elapsed = row.timestamp - previous.timestamp;
            if elapsed <= 0. {
                return Err(FoldError::NonIncreasing);
            }
            if elapsed > self.settings.max_gap {
                self.reset();
            } else if previous.proof() == Some(true) {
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
        let proof = row.proof();
        self.all_off &= proof == Some(false);
        let testing = self.settings.testing(row.timestamp);
        let mode = self.mode_suppressed(row);
        let mut raw = None;
        let mut diagnostic = None;
        let mut instant = None;
        if proof != Some(true) {
            self.reset();
        } else {
            let started = *self.running_since.get_or_insert(row.timestamp);
            if !self.bindings.complete(row) {
                self.history.clear();
            } else {
                self.history.push(Observation {
                    timestamp: row.timestamp,
                    value: row.get(self.signal).unwrap(),
                });
                let cutoff = row.timestamp - self.settings.window;
                let remove = self
                    .history
                    .iter()
                    .rposition(|point| point.timestamp <= cutoff)
                    .unwrap_or(0);
                if remove > 0 {
                    self.history.drain(..remove);
                }
                let processed = self.processed(row.timestamp);
                diagnostic = processed.diagnostic();
                if matches!(self.settings.kind, Kind::Pressure) {
                    instant = Some(
                        if self.pressure_predicate(row, row.get(Role::Pressure).unwrap()) {
                            1.
                        } else {
                            0.
                        },
                    );
                }
                if row.timestamp - started >= self.settings.holdoff
                    && (testing || mode == Some(false))
                {
                    raw = self.predicate(row, processed);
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
                let started = *self.true_since.get_or_insert(row.timestamp);
                Some(testing || row.timestamp - started >= self.settings.confirmation)
            }
        };
        self.buffers.timeline.timestamps.push(row.timestamp);
        self.buffers.timeline.raw.push(raw);
        self.buffers.timeline.confirmed.push(confirmed);
        if record {
            self.buffers.record(diagnostic, instant, mode, testing);
            self.buffers.raw.push(raw);
            self.buffers.confirmed.push(confirmed);
        }
        let output = SampleOutput { raw, confirmed };
        self.previous = Some(row);
        self.previous_output = Some(output.clone());
        Ok(output)
    }
    fn pressure_predicate(&self, row: Row, pressure: f64) -> bool {
        rules::g36::mzvav::fc01::predicate(
            pressure,
            row.get(Role::Setpoint).unwrap(),
            row.get(Role::FanSpeed).unwrap(),
            self.settings.pressure_error,
            self.settings.full_load,
            self.settings.speed_error,
        )
    }
    fn predicate(&self, row: Row, processed: Processed) -> Option<bool> {
        match processed {
            Processed::Pressure(value) => {
                value.map(|pressure| self.pressure_predicate(row, pressure))
            }
            Processed::Transitions(value) => value.map(|count| {
                rules::g36::mzvav::fc04::predicate(count, self.settings.maximum_transitions)
            }),
            Processed::Range(value) => value.map(|(min, max)| {
                rules::flatline::predicate(min, max, self.settings.range_tolerance)
            }),
        }
    }
    fn processed(&self, now: f64) -> Processed {
        match self.settings.kind {
            Kind::Pressure => Processed::Pressure(self.window().map(|value| value.0)),
            Kind::Flatline => Processed::Range(self.window().map(|(_, min, max)| (min, max))),
            Kind::Transitions => Processed::Transitions(
                self.history
                    .first()
                    .filter(|point| point.timestamp <= now - self.settings.window)
                    .map(|_| {
                        self.history
                            .windows(2)
                            .filter(|pair| {
                                pair[1].timestamp > now - self.settings.window
                                    && pair[0].value != pair[1].value
                            })
                            .count()
                    }),
            ),
        }
    }
    fn window(&self) -> Option<(f64, f64, f64)> {
        let last = self.history.last()?;
        let seconds = self.settings.window;
        if seconds == 0. {
            return Some((last.value, last.value, last.value));
        }
        let start = last.timestamp - seconds;
        if self.history.first()?.timestamp > start {
            return None;
        }
        let mut total = 0.;
        let mut min = f64::INFINITY;
        let mut max = f64::NEG_INFINITY;
        for pair in self.history.windows(2) {
            let overlap = pair[1].timestamp - pair[0].timestamp.max(start);
            if overlap > 0. {
                total += pair[0].value * overlap;
                min = min.min(pair[0].value);
                max = max.max(pair[0].value);
            }
        }
        Some((total / seconds, min, max))
    }
    fn summary(&self) -> Summary {
        let (status, reason) = if self.buffers.raw.is_empty() {
            ("not_assessed", Some("no_data"))
        } else if self.all_off {
            ("not_applicable", Some("equipment_off"))
        } else if self.active == 0. {
            ("not_assessed", Some("no_active_time"))
        } else if self.covered == 0. {
            ("not_assessed", Some("no_coverage"))
        } else if self.covered / self.active < self.settings.coverage {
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
    /// Read a repeatable snapshot; final observation contributes no forward interval.
    pub fn finish(&self) -> RuleOutput {
        self.buffers
            .clone()
            .output(self.settings.kind, self.summary())
    }
    pub(crate) fn into_output(self) -> RuleOutput {
        let summary = self.summary();
        self.buffers.output(self.settings.kind, summary)
    }
}
