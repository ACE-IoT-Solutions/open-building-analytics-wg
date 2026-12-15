use serde::Serialize;
use serde_json::{json, Value};

#[derive(Debug, Clone, Serialize)]
pub struct Error {
    pub code: String,
    pub path: String,
    pub message: String,
    #[serde(rename = "sourceSqlState", skip_serializing_if = "Option::is_none")]
    pub source_sql_state: Option<String>,
}
pub type Result<T> = std::result::Result<T, Error>;
impl Error {
    pub(crate) fn new(code: &str, path: &str, message: &str) -> Self {
        Self {
            code: code.into(),
            path: path.into(),
            message: message.into(),
            source_sql_state: None,
        }
    }
    pub(crate) fn overflow(row: usize) -> Self {
        Self {
            code: "source_execution_error".into(),
            path: format!("/rows/{row}"),
            message: "Pinned source float8 arithmetic overflow".into(),
            source_sql_state: Some("22003".into()),
        }
    }
    /// Batch refusal has no partial raw, confirmation or summary collections.
    pub fn envelope(&self) -> Value {
        if self.source_sql_state.as_deref() == Some("22003") {
            json!({"profileId":super::PROFILE_ID,"error":{"code":"source_execution_error","sourceSqlState":"22003","classification":"source_arithmetic_overflow"}})
        } else {
            json!({"profileId":super::PROFILE_ID,"error":self})
        }
    }
}
impl From<crate::openfdd_profile::error::Error> for Error {
    fn from(value: crate::openfdd_profile::error::Error) -> Self {
        Self::new(&value.code, &value.path, &value.message)
    }
}
impl std::fmt::Display for Error {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(f, "{} at {}: {}", self.code, self.path, self.message)
    }
}
impl std::error::Error for Error {}
pub(crate) fn pointer(base: &str, key: &str) -> String {
    format!("{base}/{}", key.replace('~', "~0").replace('/', "~1"))
}
