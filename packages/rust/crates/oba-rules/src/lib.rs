//! Native, SI-only educational screening rules with elapsed-time semantics.
#![deny(missing_docs)]
#![forbid(unsafe_code)]
pub mod classifier;
pub mod core;
mod independent;
pub mod rules;
pub mod stages;
mod state;
pub use classifier::{classify_operating_state, ClassifierError, StateRow};
pub use independent::{IndependentState, MixedAirState};
use serde::{Deserialize, Serialize};
pub use state::RuleState;
use std::{collections::BTreeMap, sync::OnceLock};
/// Parameter overrides keyed by declared card name.
pub type Params = BTreeMap<String, f64>;
/// One UTC observation; nonfinite values are missing.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Sample {
    /// Unix UTC seconds.
    pub timestamp: f64,
    /// Canonical role values.
    pub values: BTreeMap<String, Option<f64>>,
}
/// Columnar inputs, without a dataframe dependency.
#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Inputs {
    /// Strictly increasing Unix UTC seconds.
    pub timestamps: Vec<f64>,
    /// Equally sized role columns.
    pub columns: BTreeMap<String, Vec<Option<f64>>>,
}
/// One sample's three-valued outcome.
#[derive(Clone, Debug, Serialize, Deserialize, PartialEq)]
pub struct SampleOutput {
    /// Raw predicate, absent when not assessed.
    pub raw: Option<bool>,
    /// Fault after elapsed confirmation.
    pub confirmed: Option<bool>,
}
/// Duration-weighted batch summary.
#[derive(ts_rs::TS, Clone, Debug, Serialize, Deserialize, PartialEq)]
#[serde(rename_all = "camelCase")]
pub struct Summary {
    /// fault, pass, not_assessed or not_applicable.
    pub status: String,
    /// Assessment limitation code, if any.
    pub reason: Option<String>,
    /// Confirmed covered duration.
    pub fault_seconds: f64,
    /// Known predicate duration.
    pub covered_seconds: f64,
    /// Proven-running duration.
    pub active_seconds: f64,
}
/// Expanded evaluation timeline including held-input timer events.
#[derive(Clone, Debug, Serialize, Deserialize, PartialEq, ts_rs::TS)]
pub struct Timeline {
    /// Original and synthetic Unix UTC seconds, strictly increasing.
    pub timestamps: Vec<f64>,
    /// Predicate outcomes at all evaluation events.
    pub raw: Vec<Option<bool>>,
    /// Confirmed outcomes at all evaluation events.
    pub confirmed: Vec<Option<bool>>,
}
/// Series and summary returned by every native rule.
#[derive(ts_rs::TS, Clone, Debug, Serialize, Deserialize, PartialEq)]
pub struct RuleOutput {
    /// Raw outcomes.
    pub raw: Vec<Option<bool>>,
    /// Confirmed outcomes.
    pub confirmed: Vec<Option<bool>>,
    /// Timeline for truthful interval bands; ordinary series remain original samples only.
    pub timeline: Timeline,
    /// Native stage operands, unknown during incomplete or inapplicable windows.
    pub diagnostics: BTreeMap<String, Vec<Option<f64>>>,
    /// Finalized duration accounting.
    pub summary: Summary,
}
/// Compiled card metadata; rebuilding detects card changes automatically.
pub fn metadata() -> Vec<serde_json::Value> {
    metadata_ref().to_vec()
}
/// Read any catalog card, including explicit unavailable source profiles.
pub fn describe(id: &str) -> Result<serde_json::Value, String> {
    metadata_ref()
        .iter()
        .find(|card| card["id"] == id)
        .cloned()
        .ok_or_else(|| format!("Unknown rule: {id}"))
}
/// Reject unavailable profiles before interpreting their inputs as canonical stages.
pub fn require_native(id: &str) -> Result<(), String> {
    let card = metadata_ref()
        .iter()
        .find(|card| card["id"] == id)
        .ok_or_else(|| format!("Unknown rule: {id}"))?;
    if card["implementations"]["rust"]["status"] == "not_implemented"
        || card["pipeline"].get("profile").is_some()
    {
        return Err(format!("not_implemented: no native Rust kernel for {id}"));
    }
    Ok(())
}
fn metadata_ref() -> &'static [serde_json::Value] {
    static CARDS: OnceLock<Vec<serde_json::Value>> = OnceLock::new();
    CARDS.get_or_init(|| {
        serde_json::from_str(include_str!(concat!(env!("OUT_DIR"), "/cards.json"))).unwrap()
    })
}
/// A native rule supports identical batch and streaming evaluation.
pub trait Rule {
    /// Evaluate a strictly ordered equipment history as a fold of streaming steps.
    fn evaluate(&self, inputs: &Inputs, params: &Params) -> Result<RuleOutput, String>;
}
/// A named native rule implementing the common batch interface.
pub struct Kernel {
    /// Stable card identifier; validated at evaluation.
    pub id: String,
}
impl Rule for Kernel {
    fn evaluate(&self, inputs: &Inputs, params: &Params) -> Result<RuleOutput, String> {
        evaluate(&self.id, inputs, params)
    }
}
/// Evaluate a known rule; invalid inputs and overrides are explicit errors.
pub fn evaluate(id: &str, inputs: &Inputs, params: &Params) -> Result<RuleOutput, String> {
    RuleState::new(id, params)?.evaluate(inputs)
}
