//! Owned wire fields; declaration order matches the original sorted JSON object keys.
use super::duration::ExactSeconds;
use serde::Serialize;

#[derive(Clone, Serialize)]
pub(super) struct TimelineRow {
    pub confirmed: u8,
    pub equipment_id: String,
    pub gap_after: u8,
    pub held_seconds: ExactSeconds,
    pub proof_active: u8,
    pub raw_fault: u8,
    pub streak_elapsed: ExactSeconds,
    pub timestamp_utc: String,
}
#[derive(Serialize)]
pub(super) struct Summary {
    pub active_hours: Option<String>,
    pub covered_hours: String,
    pub equipment_id: String,
    pub fault_hours: Option<String>,
    pub fault_pct: Option<String>,
}
#[derive(Serialize)]
pub(super) struct Output {
    pub source_summary: Vec<Summary>,
    pub timeline: Vec<Option<TimelineRow>>,
}
