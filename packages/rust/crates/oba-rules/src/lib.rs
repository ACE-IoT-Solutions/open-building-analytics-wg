//! Native, SI-only educational screening rules with elapsed-time semantics.
#![deny(missing_docs)]
#![forbid(unsafe_code)]
/// Completed-window AIRCx batch APIs with explicit commissioned cohort binding.
pub mod aircx;
/// Handwritten APAR batch evaluation with explicit qualified hardware/context binding.
pub mod apar;
pub mod classifier;
// Preserve the reviewed primitive implementation; production entry points are documented below.
/// Dedicated explicit-binding CHW-1 aggregate facade; physical profile unavailable by default.
pub mod chilled_water;
pub mod condenser_water;
pub mod core;
/// Exact explicit-binding economizer batches; no plotting or streaming projection.
#[allow(missing_docs)]
pub mod economizer_screening;
mod independent;
/// Kind-preserving ordinary JSON transport for lexical request APIs.
pub mod json_transport;
/// Dedicated exact-decimal OA-1 aggregate API, gated by its own physical profile.
pub mod minimum_oa;
// Private OA-1 candidate is compiled only for crate unit tests, never shipped APIs.
#[cfg(test)]
mod oa1_candidate;
// Private CHW-1 source candidate is not compiled into shipped APIs.
#[cfg(test)]
mod chw1_candidate;
// Private condenser-water source science; no shipped API or capability.
#[cfg(test)]
mod cw3_candidate;
mod cw3_primary_candidate;
#[allow(missing_docs)]
/// Reviewed immutable Source batch implementation and primitive evidence APIs.
pub mod openfdd_profile;
/// Exact raw JSON RESET/TRIM source screening API.
pub mod reset_trim;
pub mod rules;
/// Availability-gated exact schedule/runtime source batches.
#[allow(missing_docs)]
pub mod schedule_runtime;
/// Explicit-binding six-rule AHU screening APIs, separate from the fifteen-rule Source profile.
pub mod screening_profile;
pub mod source_profile;
#[allow(missing_docs)]
mod source_screening;
pub mod stages;
mod state;
/// Availability-gated FCU raw JSON educational screening.
pub mod unitary_fcu;
pub mod unitary_szvav;
/// Explicitly commissioned, stateless VPACC batches with rich signed CUSUM diagnostics.
pub mod vpacc;
pub use classifier::{classify_operating_state, ClassifierError, StateRow};
pub use independent::{IndependentState, MixedAirState};
use serde::{Deserialize, Serialize};
pub use state::RuleState;
mod control_events;
mod prepared;
pub use prepared::{PreparedRuleState, PreparedStepError};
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
    /// Present only for an explicitly selected Source batch profile.
    #[serde(rename = "profileId", skip_serializing_if = "Option::is_none", default)]
    pub profile_id: Option<String>,
    /// Exact source decimal strings or JSON null; omitted for canonical outputs.
    #[serde(
        rename = "sourceSummary",
        skip_serializing_if = "Option::is_none",
        default
    )]
    #[ts(type = "unknown")]
    pub source_summary: Option<serde_json::Value>,
    /// Versioned execution evidence, separate from numeric series.
    #[serde(
        rename = "sourceExecution",
        skip_serializing_if = "Option::is_none",
        default
    )]
    #[ts(type = "unknown")]
    pub source_execution: Option<serde_json::Value>,
}
/// Compiled card metadata; rebuilding detects card changes automatically.
pub fn metadata() -> Vec<serde_json::Value> {
    metadata_ref().to_vec()
}
/// Read any catalog card, including explicit unavailable source profiles.
pub fn describe(id: &str) -> Result<serde_json::Value, String> {
    catalog_card(id).cloned()
}
pub(crate) fn catalog_card(id: &str) -> Result<&'static serde_json::Value, String> {
    static INDEX: OnceLock<BTreeMap<&'static str, &'static serde_json::Value>> = OnceLock::new();
    INDEX
        .get_or_init(|| {
            metadata_ref()
                .iter()
                .map(|card| (card["id"].as_str().expect("card id"), card))
                .collect()
        })
        .get(id)
        .copied()
        .ok_or_else(|| format!("Unknown rule: {id}"))
}
/// Reject unavailable profiles before interpreting their inputs as canonical stages.
pub fn require_native(id: &str) -> Result<(), String> {
    let card = catalog_card(id)?;
    if !matches!(
        card["implementations"]["rust"]["status"].as_str(),
        Some("implemented" | "verified")
    ) {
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
/// Native batch evaluation; streaming availability is specific to each policy.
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
    unitary_fcu::reject_generic(id)?;
    unitary_szvav::reject_generic(id)?;
    schedule_runtime::reject_generic(id)?;
    reset_trim::reject_generic(id)?;
    vpacc::reject_generic(id)?;
    if economizer_screening::owns(id) {
        economizer_screening::reject_generic(id)?;
    }
    if id.starts_with("aircx.") {
        aircx::preflight(id).map_err(|e| e.to_string())?;
        return Err(
            "batch_only: use aircx::evaluate_condition with explicit aircx_binding and completed-window output"
                .into(),
        );
    }
    if describe(id)?["pipeline"].get("sourceScreening").is_some() {
        require_native(id)?;
        return Err(
            "invalid_binding: screening_profile::evaluate_exact requires screening_binding".into(),
        );
    }
    if describe(id)?["pipeline"].get("apar").is_some() {
        require_native(id)?;
        return Err(
            "invalid_configuration: APAR requires apar::evaluate and explicit apar_binding".into(),
        );
    }
    if describe(id)?["pipeline"].get("profile").is_some() {
        return source_profile::evaluate_f64(id, inputs, params);
    }
    RuleState::new(id, params)?.evaluate(inputs)
}
