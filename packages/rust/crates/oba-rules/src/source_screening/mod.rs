//! Unregistered batch-only candidate. No canonical dispatch or capability changes.
mod config;
pub mod error;
mod input;
mod predicates;
mod summary;
mod temporal;
use crate::openfdd_profile::Input;
use serde_json::{json, Value};
pub const PROFILE_ID: &str = "openfdd-ahu-screening-postgres-16b34032-v1";
pub fn evaluate_unregistered(
    id: &str,
    input: &Input,
    params: Option<&Value>,
    screening_binding: &Value,
) -> error::Result<Value> {
    let config = config::Config::resolve(id, params, screening_binding)?;
    let history = input::History::prepare(input, &config)?;
    let evaluated = temporal::evaluate(&history, &config)?;
    let (summary, source_summary) = summary::summaries(&evaluated, &config)?;
    Ok(
        json!({"profileId":PROFILE_ID,"raw":evaluated.raw,"confirmed":evaluated.confirmed,"summary":summary,"sourceSummary":source_summary}),
    )
}

// Metadata/configuration access for the availability-gated public transport adapter.
pub(crate) fn trusted_definition(id: &str) -> error::Result<Value> {
    config::Rule::lookup(id).map(|(_, metadata)| metadata)
}
pub(crate) fn parameters_only(id: &str, params: Option<&Value>) -> error::Result<()> {
    let (_, metadata) = config::Rule::lookup(id)?;
    config::Config::resolve_parameters(&metadata, params).map(|_| ())
}
pub(crate) fn configuration_only(
    id: &str,
    params: Option<&Value>,
    binding: &Value,
) -> error::Result<()> {
    config::Config::resolve(id, params, binding).map(|_| ())
}
