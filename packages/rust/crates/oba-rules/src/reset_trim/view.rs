//! Immutable ownership of one complete freshly evaluated native result.
use super::{admission, output::Output, Error};
use serde::Serialize;

/// Selected original result vector; no derived or recomputed rows.
#[derive(Clone, Copy)]
pub enum OutputSection {
    /// Complete native timeline, in original order.
    Timeline,
    /// Original source equipment summaries.
    SourceSummary,
}
/// One complete current result. Views borrow its original fields without evaluation.
pub struct EvaluatedBatch(pub(super) Output);
impl EvaluatedBatch {
    /// Serialize the complete unchanged native JSON envelope on demand.
    pub fn full_json(&self) -> Result<String, Error> {
        serialize(&self.0)
    }
    /// Serialize counts and both bounded initial row arrays.
    pub fn initial_view_json(&self, start: u64) -> Result<String, Error> {
        validate_window(start, 200)?;
        #[derive(Serialize)]
        #[serde(rename_all = "camelCase")]
        struct View<'a> {
            timeline_count: usize,
            summary_count: usize,
            timeline_rows: &'a [Option<super::output::TimelineRow>],
            summary_rows: &'a [super::output::Summary],
        }
        let begin = start.min(self.0.timeline.len() as u64) as usize;
        let end = begin.saturating_add(200).min(self.0.timeline.len());
        serialize(&View {
            timeline_count: self.0.timeline.len(),
            summary_count: self.0.source_summary.len(),
            timeline_rows: &self.0.timeline[begin..end],
            summary_rows: &self.0.source_summary[..self.0.source_summary.len().min(200)],
        })
    }
    /// Serialize a bounded slice, preserving every original row field and number lexeme.
    pub fn window_json(
        &self,
        section: OutputSection,
        start: u64,
        count: usize,
    ) -> Result<String, Error> {
        validate_window(start, count)?;
        match section {
            OutputSection::Timeline => {
                let begin = start.min(self.0.timeline.len() as u64) as usize;
                let end = begin.saturating_add(count).min(self.0.timeline.len());
                serialize(&self.0.timeline[begin..end])
            }
            OutputSection::SourceSummary => {
                let begin = start.min(self.0.source_summary.len() as u64) as usize;
                let end = begin.saturating_add(count).min(self.0.source_summary.len());
                serialize(&self.0.source_summary[begin..end])
            }
        }
    }
}
fn validate_window(start: u64, count: usize) -> Result<(), Error> {
    if start > 9_007_199_254_740_991 || !(1..=200).contains(&count) {
        return Err(admission::fail("invalid_window", "/window"));
    }
    Ok(())
}
fn serialize<T: Serialize + ?Sized>(value: &T) -> Result<String, Error> {
    serde_json::to_string(value).map_err(|_| admission::fail("worker_error", ""))
}
#[cfg(test)]
#[path = "view_tests.rs"]
mod tests;
