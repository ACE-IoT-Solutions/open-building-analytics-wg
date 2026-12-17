//! Fixed named context for typed native refusals; no successful-prefix aggregate.
use serde_json::{json, Value};
/// A dedicated CHW-1 native refusal, distinct from unavailable global/sample coverage.
#[derive(Debug)]
pub struct ChilledWaterError {
    pub(crate) code: &'static str,
    pub(crate) path: String,
    pub(crate) message: String,
    pub(crate) sqlstate: Option<&'static str>,
}
impl ChilledWaterError {
    pub(crate) fn new(code: &'static str, path: &str, message: impl Into<String>) -> Self {
        Self {
            code,
            path: path.into(),
            message: message.into(),
            sqlstate: None,
        }
    }
    pub(crate) fn invariant(error: crate::openfdd_profile::error::Error) -> Self {
        panic!("Unsupported CHW codec invariant: {error}")
    }
    pub(crate) fn source(error: crate::openfdd_profile::error::Error) -> Self {
        assert!(
            matches!(error.code.as_str(), "float_overflow"),
            "Unsupported CHW codec invariant: {error}"
        );
        Self {
            code: "source_execution_error",
            path: String::new(),
            message: "Source float8 subtraction overflow.".into(),
            sqlstate: Some("22003"),
        }
    }
    /// Stable refusal code.
    pub fn code(&self) -> &str {
        self.code
    }
    /// Path in the original request, before grouping/conversion.
    pub fn path(&self) -> &str {
        &self.path
    }
    /// Optional independently justified source SQLSTATE.
    pub fn sql_state(&self) -> Option<&str> {
        self.sqlstate
    }
    /// Complete selected-profile diagnostic; never inspect a caller payload here.
    pub fn envelope(&self) -> Value {
        let mut error = json!({"code":self.code,"path":self.path,"message":self.message});
        if let Some(state) = self.sqlstate {
            error["sqlState"] = json!(state);
        }
        json!({"profileId":super::PROFILE,"ruleId":super::RULE,"error":error})
    }
}
impl std::fmt::Display for ChilledWaterError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.write_str(&self.message)
    }
}
impl std::error::Error for ChilledWaterError {}
pub(super) fn unavailable() -> ChilledWaterError {
    ChilledWaterError::new("profile_unavailable", "", "CHW-1 profile is unavailable.")
}
