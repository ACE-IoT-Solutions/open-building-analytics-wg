//! Test-only OA-1 private source candidate; no public capability or dispatch.
mod evaluate;
mod input;
mod json;
mod parameters;
mod summary;
#[cfg(test)]
mod tests;
use serde_json::Value;
const PROFILE: &str = "openfdd-minimum-oa-postgres-16b34032-v1";
const RULE: &str = "openfdd.oa-1";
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
        let mut value = Self::new("source_execution_error", "", error.to_string());
        value.sqlstate = Some(if error.code == "division_by_zero" {
            "22012"
        } else {
            "22003"
        });
        value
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
fn run(selector: &str, raw: &[u8], admission: Option<&Admission<'_>>) -> Result<Output> {
    match admission {
        Some(value) if value.enabled && value.profile == PROFILE && value.rule == RULE => (),
        _ => {
            return Err(Error::new(
                "candidate_unavailable",
                "",
                "Private OA-1 candidate is unavailable",
            ))
        }
    }
    if selector != RULE {
        return Err(Error::new(
            "rule_identity",
            "",
            "Expected exact private OA-1 selector",
        ));
    }
    let root = json::parse(raw)?;
    let input = input::prepare(&root)?;
    let parameters = parameters::prepare(json::required(
        &root,
        "parameterization",
        "parameters",
        "/parameterization",
    )?)?;
    let aggregate = evaluate::run(&input, &parameters)?;
    Ok(Output {
        envelope: serde_json::json!({"profileId":PROFILE,"equipmentId":input.equipment,"aggregate":aggregate}),
        raw_request: raw.to_vec(),
    })
}
