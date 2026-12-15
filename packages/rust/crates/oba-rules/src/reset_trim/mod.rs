//! Exact RESET/TRIM educational reference screening batches, not commissioned controls.
#[allow(missing_docs)]
mod admission;
mod clock;
mod float;
mod ingress;
mod kernel;
mod numeric;
/// Stable semantic or source-execution refusal, preserving the reviewed error ABI.
pub use admission::Error;
use serde_json::{json, Value};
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
    // Preserve the source admission phases before checking the selected public rule identity.
    let admitted = admission::Request::admit_ordered(&request, &order)?;
    if admitted.reset != (id == "openfdd.reset-1") {
        return Err(admission::fail("rule", "/rule_id"));
    }
    kernel::evaluate_admitted(admitted)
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
