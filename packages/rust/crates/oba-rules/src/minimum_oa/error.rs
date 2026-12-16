//! Versioned public diagnostics; source failures have no partial aggregate.
use serde::Serialize;
use std::fmt;
/// Canonical OA-1 refusal, separate from upstream renderer exceptions.
#[derive(Debug, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct MinimumOaError {
    /// Closed diagnostic code.
    pub code: &'static str,
    /// Canonical JSON pointer, or empty at the whole request.
    pub path: String,
    /// Explanatory OBA text, not a source quotation.
    pub message: String,
    /// Supported original PostgreSQL arithmetic state, otherwise null.
    pub source_sql_state: Option<&'static str>,
}
impl MinimumOaError {
    pub(super) fn new(code: &'static str, path: &str, message: impl Into<String>) -> Self {
        Self {
            code,
            path: path.into(),
            message: message.into(),
            source_sql_state: None,
        }
    }
    pub(super) fn source(error: crate::openfdd_profile::error::Error) -> Self {
        if error.code == "division_by_zero" {
            // Source11 and strict clocks exclude this; never claim a proven 22003.
            panic!("Unreachable OA-1 source zero-division invariant");
        }
        let mut result = Self::new(
            "source_execution_error",
            "",
            "Source float8 arithmetic is not representable.",
        );
        result.source_sql_state = Some("22003");
        result
    }
    /// Exact fixed selected-profile envelope, independent of caller payload.
    pub fn envelope(&self) -> serde_json::Value {
        serde_json::json!({"profileId":super::PROFILE,"ruleId":super::RULE,"error":self})
    }
}
impl fmt::Display for MinimumOaError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str(&self.message)
    }
}
impl std::error::Error for MinimumOaError {}
pub(super) fn unavailable() -> MinimumOaError {
    MinimumOaError::new("profile_unavailable", "", "OA-1 profile is unavailable.")
}
