//! Exact RESET/TRIM educational reference screening batches, not commissioned controls.
#[allow(missing_docs)]
mod admission;
mod clock;
mod duration;
mod float;
mod ingress;
mod kernel;
mod numeric;
mod output;
mod view;
/// Stable semantic or source-execution refusal, preserving the reviewed error ABI.
pub use admission::Error;
use serde_json::{json, Value};
/// Complete current-result ownership and bounded wire views.
pub use view::{EvaluatedBatch, OutputSection};
/// Fixed source profile identity; this does not advertise catalog capability.
pub const PROFILE_ID: &str = admission::PROFILE;
impl std::fmt::Display for Error {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(f, "{} at {}", self.code, self.path)
    }
}
impl std::error::Error for Error {}
impl Error {
    /// Complete original ABI envelope, including SQLSTATE only for source execution errors.
    pub fn envelope(&self) -> Value {
        match self.sqlstate {
            Some(sqlstate) => {
                json!({"error":{"code":self.code,"path":self.path,"sqlstate":sqlstate}})
            }
            None => json!({"error":{"code":self.code,"path":self.path}}),
        }
    }
}
pub(crate) fn owns(id: &str) -> bool {
    matches!(id, "openfdd.reset-1" | "openfdd.trim-1")
}
/// Check ordinary catalog availability before parsing JSON or reading a request path.
/// Source-card admission is a separate change; absent cards remain unavailable.
pub fn ensure_available(id: &str) -> Result<(), Error> {
    if !owns(id) {
        return Err(admission::fail("unknown_rule", "/ruleId"));
    }
    crate::require_native(id).map_err(|_| admission::fail("not_implemented", "/ruleId"))
}
/// Run the dedicated exact JSON ABI after catalog availability is established.
/// Decimal lexemes are parsed directly, without an intermediate binary64 transport.
pub fn evaluate_request(id: &str, request: &str) -> Result<Value, Error> {
    ensure_available(id)?;
    evaluate_admitted_request(id, request)
}
fn evaluate_admitted_request(id: &str, request: &str) -> Result<Value, Error> {
    let (request, order) = ingress::parse(request)?;
    kernel::evaluate_admitted(admit_parsed(id, &request, &order)?)
}
fn admit_parsed(
    id: &str,
    request: &Value,
    order: &ingress::Order,
) -> Result<admission::Request, Error> {
    // Preserve all source admission phases before selected public rule identity.
    let admitted = admission::Request::admit_ordered(request, order)?;
    if admitted.reset != (id == "openfdd.reset-1") {
        return Err(admission::fail("rule", "/rule_id"));
    }
    Ok(admitted)
}
/// Complete fresh evaluation with owned serializable fields and no intermediate output maps.
pub fn evaluate_serializable_request(
    id: &str,
    request: &str,
) -> Result<impl serde::Serialize, Error> {
    ensure_available(id)?;
    let (request, order) = ingress::parse(request)?;
    kernel::evaluate_serializable(admit_parsed(id, &request, &order)?)
}
/// Owned immutable history transport. No admitted rows, clocks, controls or results are retained.
#[derive(Default)]
pub struct RetainedInput {
    history: Option<ingress::History>,
}
impl RetainedInput {
    /// Release the entire captured history and source key order.
    pub fn clear(&mut self) {
        self.history = None;
    }
    /// Reparse all current metadata and run full native admission and evaluation afresh.
    pub fn evaluate_serializable(
        &mut self,
        id: &str,
        text: &str,
    ) -> Result<impl serde::Serialize, Error> {
        let result = self.evaluate_owned(id, text);
        if result.is_err() {
            self.clear();
        }
        result
    }
    /// Evaluate every native row freshly and return its immutable complete owner.
    pub fn evaluate_complete(&mut self, id: &str, text: &str) -> Result<EvaluatedBatch, Error> {
        let result = self.evaluate_owned(id, text).map(EvaluatedBatch);
        if result.is_err() {
            self.clear();
        }
        result
    }
    fn evaluate_owned(&mut self, id: &str, text: &str) -> Result<output::Output, Error> {
        ensure_available(id)?;
        let mut parsed = ingress::parse_reusing(text, self.history.take())?;
        let admitted = admit_parsed(id, &parsed.value, &parsed.order)?;
        self.history = parsed.take_history();
        kernel::evaluate_serializable(admitted)
    }
}
/// Reject generic transport before accessing history, parameters or columns.
pub fn reject_generic(id: &str) -> Result<(), String> {
    if owns(id) {
        ensure_available(id).map_err(|error| error.to_string())?;
        return Err(
            "batch_only: use reset_trim::evaluate_request / run_reset_trim with raw JSON".into(),
        );
    }
    Ok(())
}
#[cfg(test)]
mod tests;

#[cfg(test)]
mod test_execution;
#[cfg(test)]
mod test_ordering;
#[cfg(test)]
mod test_source_experiments;

#[cfg(test)]
mod kind_controls;

#[cfg(test)]
mod ingress_controls;

#[cfg(test)]
mod retained_controls;
