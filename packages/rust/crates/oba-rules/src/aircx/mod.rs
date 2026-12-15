//! Completed-window educational screening with explicit commissioned cohort binding.
//! This batch API has no raw/confirmed or fault-duration projection.
mod native;
mod types;
use serde_json::{json, Value};
pub use types::{AircxError, AircxOutput};

/// Check availability before decoding any caller-controlled JSON or files.
pub fn preflight(condition_id: &str) -> Result<(), AircxError> {
    let definitions: Value = serde_json::from_str(include_str!("data/conditions.json"))
        .expect("Reviewed packaged C6 condition vocabulary");
    if definitions.get(condition_id).is_none() {
        return Err(AircxError::new("unknown_rule", "/conditionId"));
    }
    let card = crate::describe(condition_id)
        .map_err(|_| AircxError::new("not_implemented", "/conditionId"))?;
    crate::require_native(condition_id)
        .map_err(|_| AircxError::new("not_implemented", "/conditionId"))?;
    check_pipeline(
        condition_id,
        &definitions[condition_id]["groupId"],
        &card["pipeline"],
    )
}

fn check_pipeline(condition_id: &str, group: &Value, pipeline: &Value) -> Result<(), AircxError> {
    let expected = json!({"aircx": {
        "policyId": "oba-aircx-pnnl27338-corrected-v1",
        "conditionId": condition_id,
        "groupId": group,
    }});
    if pipeline != &expected {
        return Err(AircxError::new("invalid_configuration", "/card/pipeline"));
    }
    Ok(())
}

/// Evaluate an original JSON observation table, retaining exact microsecond clocks.
/// Availability precedes binding, parameters and whole-table admission. No streaming is implied.
pub fn evaluate_condition(
    condition_id: &str,
    frame: &Value,
    parameters: Option<&Value>,
    aircx_binding: &Value,
) -> Result<AircxOutput, AircxError> {
    preflight(condition_id)?;
    evaluate_admitted(condition_id, frame, parameters, aircx_binding)
}

fn evaluate_admitted(
    condition_id: &str,
    frame: &Value,
    parameters: Option<&Value>,
    aircx_binding: &Value,
) -> Result<AircxOutput, AircxError> {
    let run = native::boundary::admit(condition_id, frame, aircx_binding, parameters)
        .map_err(|(code, path)| AircxError::new(code, &path))?;
    serde_json::from_value(native::engine::evaluate(run))
        .map_err(|_| AircxError::new("internal_output_error", "/output"))
}

/// Evaluate a JSON request after checking availability, returning a JSON envelope string.
/// Request fields are `aircx_binding`, `parameters` and `frame`; binding is admitted first.
pub fn evaluate_json(condition_id: &str, request: &str) -> String {
    let result = (|| {
        preflight(condition_id)?;
        let value: Value = serde_json::from_str(request)
            .map_err(|_| AircxError::new("invalid_shape", "/request"))?;
        if !value.is_object()
            || value
                .as_object()
                .unwrap()
                .keys()
                .any(|key| !matches!(key.as_str(), "frame" | "parameters" | "aircx_binding"))
        {
            return Err(AircxError::new("invalid_shape", "/request"));
        }
        evaluate_admitted(
            condition_id,
            &value["frame"],
            value.get("parameters"),
            &value["aircx_binding"],
        )
    })();
    match result {
        Ok(output) => serde_json::to_string(&output).expect("Finite native C6 output"),
        Err(error) => error.envelope().to_string(),
    }
}

#[cfg(test)]
mod integration_controls;
