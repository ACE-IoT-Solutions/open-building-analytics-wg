//! Private CHW-1 source candidate. This entire module is crate-test-only.
mod bound;
mod engine;
mod input;
mod json;
mod parameters;
mod summary;
mod tests;
use serde_json::{json, Value};
const PROFILE: &str = "openfdd-chw-low-dt-postgres-16b34032-v1";
const RULE: &str = "openfdd.chw-1";
#[derive(Debug)]
struct Error {
    code: &'static str,
    path: String,
    message: String,
    sqlstate: Option<&'static str>,
}
impl Error {
    fn new(code: &'static str, path: &str, message: impl Into<String>) -> Self {
        Self {
            code,
            path: path.into(),
            message: message.into(),
            sqlstate: None,
        }
    }
    fn source(error: crate::openfdd_profile::error::Error) -> Self {
        // Only independently witnessed float failures may claim source SQLSTATE.
        assert!(
            matches!(error.code.as_str(), "float_overflow" | "float_underflow"),
            "Unsupported codec invariant: {error}"
        );
        Self {
            code: "source_execution_error",
            path: String::new(),
            message: error.to_string(),
            sqlstate: Some("22003"),
        }
    }
    fn invariant(error: crate::openfdd_profile::error::Error) -> Self {
        Self::new("internal_invariant", "", error.to_string())
    }
}
type Result<T> = std::result::Result<T, Error>;
struct Admission<'a> {
    profile: &'a str,
    rule: &'a str,
    enabled: bool,
}
#[derive(Debug)]
struct Output {
    envelope: Value,
    raw_request: Vec<u8>,
}
fn preflight(selector: &str, admission: Option<&Admission<'_>>) -> Result<()> {
    match admission {
        Some(a) if a.enabled && a.profile == PROFILE && a.rule == RULE => (),
        _ => {
            return Err(Error::new(
                "candidate_unavailable",
                "",
                "Private CHW-1 candidate unavailable",
            ))
        }
    }
    if selector != RULE {
        return Err(Error::new(
            "rule_identity",
            "",
            "Expected exact CHW-1 selector",
        ));
    }
    Ok(())
}
fn run(
    selector: &str,
    raw: &[u8],
    admission: Option<&Admission<'_>>,
    missing_column: Option<&str>,
) -> Result<Output> {
    preflight(selector, admission)?;
    let root = json::parse(raw)?;
    let groups = input::prepare(&root)?;
    let selected = parameters::prepare(&root)?;
    if let Some(column) = missing_column {
        if !input::ROLES.contains(&column) {
            return Err(Error::new("columns", "", "Unknown relation-column control"));
        }
        let mut error = Error::new(
            "source_execution_error",
            "",
            "Source relation column does not exist",
        );
        error.sqlstate = Some("42703");
        return Err(error);
    }
    // Retain local ownership until every group succeeds; no successful-prefix result.
    let aggregates = groups
        .iter()
        .map(|(identity, rows)| engine::evaluate(identity, rows, &selected))
        .collect::<Result<Vec<_>>>()?;
    Ok(Output {
        envelope: json!({"profileId":PROFILE,"aggregates":aggregates}),
        raw_request: raw.to_vec(),
    })
}
