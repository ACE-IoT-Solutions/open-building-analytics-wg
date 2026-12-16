//! Complete typed storage. Declaration order is the historical BTree wire order.
use serde::Serialize;
use std::collections::BTreeMap;
#[derive(Serialize)]
#[serde(rename_all = "camelCase")]
pub(super) struct Output {
    pub equipment_id: String,
    pub policy_id: &'static str,
    pub result: Result,
    pub rule_id: String,
    pub trace: Trace,
    pub transport_id: &'static str,
}
#[derive(Serialize)]
#[serde(rename_all = "camelCase")]
pub(super) struct Result {
    pub confirmed: Vec<Option<bool>>,
    pub policy_id: &'static str,
    pub raw: Vec<Option<bool>>,
    pub summary: Summary,
    pub unsuppressed_confirmed: Vec<Option<bool>>,
}
#[derive(Serialize)]
#[serde(rename_all = "camelCase")]
pub(super) struct Trace {
    pub held_seconds: Vec<f64>,
    pub operator_suppression: Vec<Option<bool>>,
    pub processed_means: BTreeMap<String, Vec<Mean>>,
    pub raw_reason: Vec<Option<&'static str>>,
    pub segments: Vec<Segment>,
    pub state: Vec<State>,
    pub timestamp_utc: Vec<String>,
    pub transition_count: Vec<Option<f64>>,
}
#[derive(Serialize)]
#[serde(rename_all = "camelCase")]
pub(super) struct Summary {
    pub active_seconds: f64,
    pub covered_seconds: f64,
    pub fault_seconds: f64,
    pub reason: Option<&'static str>,
    pub status: &'static str,
}
#[derive(Clone, Serialize)]
pub(super) struct State {
    pub reason: Option<String>,
    pub state: Option<u8>,
}
#[derive(Clone, Copy, Serialize)]
pub(super) struct Mean {
    pub ready: bool,
    pub reason: Option<&'static str>,
    pub value: Option<f64>,
}
#[derive(Serialize)]
#[serde(rename_all = "camelCase")]
pub(super) struct Segment {
    pub active_seconds: f64,
    pub confirmed: Option<bool>,
    pub covered_seconds: f64,
    pub end_offset_seconds: f64,
    pub event: &'static str,
    pub fault_seconds: f64,
    pub operator_suppression: Option<bool>,
    pub raw: Option<bool>,
    pub reason: Option<&'static str>,
    pub source_row: usize,
    pub start_offset_seconds: f64,
    pub state: State,
    pub unsuppressed_confirmed: Option<bool>,
}
pub(super) const SEGMENT_FIELDS: [&str; 13] = [
    "activeSeconds",
    "confirmed",
    "coveredSeconds",
    "endOffsetSeconds",
    "event",
    "faultSeconds",
    "operatorSuppression",
    "raw",
    "reason",
    "sourceRow",
    "startOffsetSeconds",
    "state",
    "unsuppressedConfirmed",
];
impl State {
    // Adapt the existing derived object; classification remains in state.rs.
    pub fn from_native(value: &serde_json::Value) -> Self {
        Self {
            reason: value["reason"].as_str().map(str::to_owned),
            state: value["state"]
                .as_u64()
                .map(|n| u8::try_from(n).expect("native state")),
        }
    }
}
// Move admitted strings without reformatting or borrowing caller memory.
pub(super) fn string(value: serde_json::Value) -> String {
    match value {
        serde_json::Value::String(value) => value,
        _ => panic!("native string"),
    }
}
pub(super) fn strings(value: serde_json::Value) -> Vec<String> {
    match value {
        serde_json::Value::Array(values) => values.into_iter().map(string).collect(),
        _ => panic!("native timestamps"),
    }
}
