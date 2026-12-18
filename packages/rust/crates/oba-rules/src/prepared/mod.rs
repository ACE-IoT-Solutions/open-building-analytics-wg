//! Explicit finite-capacity edge stepping; existing archive APIs remain unchanged.
use crate::{
    control_events::MAX_CONTROL_EVENTS, Params, RuleOutput, RuleState, Sample, SampleOutput,
};
mod error;
pub(crate) use error::FoldError;
pub use error::PreparedStepError;

/// Native canonical state provisioned once for at most `capacity` physical rows.
///
/// Successful borrowed steps and declared timestamp/capacity refusals allocate and
/// deallocate nothing after construction. The caller owns and can reuse its input
/// map. All rows/diagnostics are retained; this is not an unbounded stream promise.
/// `finish` deliberately creates an owned allocating snapshot outside that hotpath.
pub struct PreparedRuleState {
    inner: RuleState,
    capacity: usize,
    accepted: usize,
    previous: Option<f64>,
}
impl PreparedRuleState {
    /// Apply existing native availability/parameter gates, then provision storage.
    pub fn new(id: &str, params: &Params, capacity: usize) -> Result<Self, String> {
        let mut inner = RuleState::new(id, params)?;
        let timeline = capacity
            .checked_mul(MAX_CONTROL_EVENTS + 1)
            .ok_or("Prepared timeline capacity overflow")?;
        inner
            .reserve_steps(capacity, timeline)
            .map_err(|error| format!("Prepared storage allocation failed: {error}"))?;
        Ok(Self {
            inner,
            capacity,
            accepted: 0,
            previous: None,
        })
    }
    /// Finite clock, increasing clock, then capacity are checked before mutation.
    pub fn try_step_ref(&mut self, sample: &Sample) -> Result<SampleOutput, PreparedStepError> {
        if !sample.timestamp.is_finite() {
            return Err(PreparedStepError::NonFiniteTimestamp);
        }
        if self.previous.is_some_and(|time| sample.timestamp <= time) {
            return Err(PreparedStepError::NonIncreasingTimestamp);
        }
        if self.accepted == self.capacity {
            return Err(PreparedStepError::CapacityExceeded);
        }
        let output = self
            .inner
            .step_ref(sample)
            .map_err(|_| PreparedStepError::InvariantViolation)?;
        self.accepted += 1;
        self.previous = Some(sample.timestamp);
        Ok(output)
    }
    /// Number of successfully accepted physical observations, excluding control cuts.
    pub fn accepted(&self) -> usize {
        self.accepted
    }
    /// Explicit remaining physical-row budget; no automatic growth or eviction.
    pub fn remaining(&self) -> usize {
        self.capacity - self.accepted
    }
    /// Return an owned repeatable snapshot; allocation here is outside stepping.
    pub fn finish(&self) -> RuleOutput {
        self.inner.finish()
    }
}

#[cfg(test)]
mod tests;
