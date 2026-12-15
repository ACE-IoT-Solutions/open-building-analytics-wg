use serde::{Deserialize, Serialize};
use serde_json::{json, Value};
use std::{collections::BTreeMap, fmt};

/// Exact completed-window result, deliberately separate from `RuleOutput`.
/// Nested records retain their reviewed tagged JSON vocabulary and decimal microtick strings.
#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
#[serde(rename_all = "camelCase", deny_unknown_fields)]
pub struct AircxOutput {
    /// Versioned completed-window policy identity.
    pub profile_id: String,
    /// Selected immutable condition identity.
    pub condition_id: String,
    /// Airside, economizer or hot-water source group.
    pub group_id: String,
    /// Explicit commissioned equipment identity.
    pub equipment_id: String,
    /// Number of original observations, including excluded and unknown rows.
    pub input_count: usize,
    /// Actually completed windows/local dates and independent companions.
    pub completed_records: Vec<Value>,
    /// Per-original-row admission, proof, collector and sensor evidence.
    pub observation_eligibility: Vec<Value>,
    /// Unfinished actual banks/dates at EOF; no synthetic completion.
    pub pending_state: Vec<Value>,
    /// Interrupted nonempty banks with original sample bounds.
    pub aborted_banks: Vec<Value>,
    /// Resolved canonical/default/source-wire values, explicit flags and exact wireHex.
    pub parameter_evidence: BTreeMap<String, Value>,
}

/// Stable typed boundary refusal; never a fabricated C6 assessment.
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct AircxError {
    /// Reviewed refusal category.
    pub code: String,
    /// Escaped JSON pointer to the rejected input.
    pub path: String,
}
impl AircxError {
    pub(crate) fn new(code: &str, path: &str) -> Self {
        Self {
            code: code.into(),
            path: path.into(),
        }
    }
    /// Preserve the frozen minimal error envelope.
    pub fn envelope(&self) -> Value {
        json!({"error": {"code": self.code, "path": self.path}})
    }
}
impl fmt::Display for AircxError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "{} at {}", self.code, self.path)
    }
}
impl std::error::Error for AircxError {}
