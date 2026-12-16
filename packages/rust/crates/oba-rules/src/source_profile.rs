//! Public retrospective Source batch API and clock-only plotting transport.
use crate::openfdd_profile::{self as source, clock};
use crate::{describe, require_native, Inputs, Params, RuleOutput};
use serde_json::{json, Value};
/// Stable code/path/message Source refusal.
pub use source::Error as SourceError;
/// Columnar input retaining JSON cell types at the native Source boundary.
pub use source::Input as SourceInput;
/// Exact UTC text, uniquely reconstructable f64 seconds, or integer microsecond clock.
pub use source::Timestamp as SourceTimestamp;

/// Evaluate the complete Source clock domain with actual captured execution evidence.
pub fn evaluate_source_input(
    id: &str,
    input: &SourceInput,
    params: Option<&Value>,
) -> Result<RuleOutput, SourceError> {
    let fail = |message: String| SourceError {
        code: if message.starts_with("batch_only") {
            "batch_only"
        } else {
            "not_implemented"
        }
        .into(),
        path: "/ruleId".into(),
        message,
    };
    crate::unitary_fcu::reject_generic(id).map_err(fail)?;
    crate::unitary_szvav::reject_generic(id).map_err(fail)?;
    crate::reset_trim::reject_generic(id).map_err(fail)?;
    require_native(id).map_err(fail)?;
    let card = describe(id).map_err(fail)?;
    let mut output = source::evaluate_with_diagnostics(&card, input, params)?;
    let evidence = &output["sourceExecution"];
    let coordinates: Vec<f64> = evidence["clockUnixSecondsFloat64Hex"]
        .as_array()
        .expect("clock")
        .iter()
        .map(|token| {
            f64::from_bits(u64::from_str_radix(token.as_str().expect("hex"), 16).expect("bits"))
        })
        .collect();
    let ticks: Vec<i128> = evidence["clockMicroseconds"]
        .as_array()
        .expect("ticks")
        .iter()
        .map(|token| token.as_str().expect("tick").parse().expect("integer tick"))
        .collect();
    let available = coordinates.windows(2).all(|v| v[0] < v[1])
        && coordinates
            .iter()
            .zip(ticks)
            .all(|(coordinate, tick)| clock::float_tick(*coordinate) == Ok(tick));
    output["timeline"] = if available {
        json!({"timestamps":coordinates,"raw":output["raw"],"confirmed":output["confirmed"]})
    } else {
        json!({"timestamps":[],"raw":[],"confirmed":[]})
    };
    let exact_source_summary = output.get("sourceSummary").cloned();
    let mut typed: RuleOutput = serde_json::from_value(output).map_err(|error| SourceError {
        code: "invalid_output".into(),
        path: String::new(),
        message: error.to_string(),
    })?;
    typed.source_summary = exact_source_summary;
    Ok(typed)
}
/// Typed-f64 compatibility entry point; exact text/microsecond input uses `evaluate_source_input`.
pub fn evaluate_f64(id: &str, inputs: &Inputs, params: &Params) -> Result<RuleOutput, String> {
    crate::unitary_fcu::reject_generic(id)?;
    crate::unitary_szvav::reject_generic(id)?;
    crate::reset_trim::reject_generic(id)?;
    let source = SourceInput {
        timestamps: inputs
            .timestamps
            .iter()
            .copied()
            .map(SourceTimestamp::Seconds)
            .collect(),
        columns: inputs
            .columns
            .iter()
            .map(|(name, values)| (name.clone(), values.iter().map(|v| json!(v)).collect()))
            .collect(),
    };
    let overrides = serde_json::to_value(params).map_err(|e| e.to_string())?;
    evaluate_source_input(id, &source, Some(&overrides)).map_err(|e| e.to_string())
}
/// Validate full UTC text before one correctly rounded, unique f64 coordinate projection.
pub fn utc_f64(token: &str) -> Result<f64, SourceError> {
    let tick = clock::parse_utc(token)?;
    let value = clock::exact_ratio(tick, 1_000_000)?;
    if clock::float_tick(value)? != tick {
        return Err(SourceError {
            code: "timestamp_precision".into(),
            path: String::new(),
            message: "UTC clock is outside the browser f64 subset".into(),
        });
    }
    Ok(value)
}
