//! Primary profile diagnostic only; no PostgreSQL SQLSTATE fabrication.
use serde_json::{json, Value};
/// Dedicated atomic primary-source refusal, without SQLSTATE inference.
#[derive(Debug)]
pub struct CondenserWaterError {
    pub(crate) code: &'static str,
    pub(crate) path: String,
    pub(crate) message: String,
    pub(crate) source_type: Option<&'static str>,
}
impl CondenserWaterError {
    pub(crate) fn new(code: &'static str, path: &str, message: &str) -> Self {
        Self {
            code,
            path: path.into(),
            message: message.into(),
            source_type: None,
        }
    }
    /// Stable selected-profile refusal code.
    pub fn code(&self) -> &str {
        self.code
    }
    /// Pointer in the untouched public request.
    pub fn path(&self) -> &str {
        &self.path
    }
    /// Complete native wire envelope without reading caller payload.
    pub fn envelope(&self, selector: &str) -> Value {
        let mut value = json!({"profileId":super::PROFILE,"ruleId":selector,
            "code":self.code,"path":self.path,"message":self.message});
        if let Some(kind) = self.source_type {
            value["sourceType"] = json!(kind);
            value["phase"] = json!("physical");
        }
        json!({"error":value})
    }
}
impl std::fmt::Display for CondenserWaterError {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.write_str(&self.message)
    }
}
impl std::error::Error for CondenserWaterError {}
pub(super) fn unavailable() -> CondenserWaterError {
    CondenserWaterError::new(
        "profile_unavailable",
        "",
        "Named primary CW3 profile is unavailable.",
    )
}
