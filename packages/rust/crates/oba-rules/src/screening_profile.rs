//! Availability-gated, explicit-binding six-screen APIs and plotting transport.
/// Exact input retaining UTC text, integer microseconds or uniquely admitted float seconds.
pub use crate::openfdd_profile::Input as ScreeningInput;
/// Exact clock variant accepted by the screening input.
pub use crate::openfdd_profile::Timestamp as ScreeningTimestamp;
use crate::openfdd_profile::{clock, Input, Timestamp};
use crate::{describe, require_native, source_screening as native, RuleOutput};
/// Typed source-screening failures with code, JSON pointer and optional SQLSTATE.
pub use native::error::Error as ScreeningError;
use serde_json::{json, Value};

fn checked_card(id: &str) -> Result<(), ScreeningError> {
    require_native(id).map_err(|message| ScreeningError {
        code: if message.starts_with("Unknown rule") {
            "unknown_rule"
        } else {
            "not_implemented"
        }
        .into(),
        path: "/ruleId".into(),
        message,
        source_sql_state: None,
    })?;
    let card = describe(id).expect("availability checked");
    let metadata = native::trusted_definition(id)?;
    let pipeline = json!({"sourceScreening":{"id":native::PROFILE_ID,"sourceRuleId":metadata["sourceRuleId"],"pollSecondsParameter":"pollSeconds"}});
    for (name, expected) in [
        ("id", metadata["cardId"].clone()),
        ("family", json!("openfdd")),
        ("specVersion", json!("0.4.0")),
        ("pipeline", pipeline),
        ("roles", metadata["roles"].clone()),
        ("parameters", metadata["parameters"].clone()),
    ] {
        if card[name] != expected {
            return Err(native::error::Error::new(
                "invalid_card",
                &format!("/card/{name}"),
                "Card differs from immutable screening metadata",
            ));
        }
    }
    if card["logic"]["kind"] != "procedural" || card["logic"]["steps"] != metadata["steps"] {
        return Err(native::error::Error::new(
            "invalid_card",
            "/card/logic",
            "Card procedure differs from the fixed profile",
        ));
    }
    Ok(())
}
/// Validate parameters before browser binding/input deserialization; no fabricated binding.
pub fn preflight_parameters(id: &str, params: Option<&Value>) -> Result<(), ScreeningError> {
    checked_card(id)?;
    native::parameters_only(id, params)
}
/// Validate the actual current parameter and binding pair before input deserialization.
pub fn preflight_configuration(
    id: &str,
    params: Option<&Value>,
    binding: &Value,
) -> Result<(), ScreeningError> {
    checked_card(id)?;
    native::configuration_only(id, params, binding)
}
/// Evaluate all five fields across the full admitted exact microsecond clock domain.
pub fn evaluate_exact(
    id: &str,
    input: &Input,
    params: Option<&Value>,
    screening_binding: &Value,
) -> Result<Value, ScreeningError> {
    checked_card(id)?;
    native::evaluate_unregistered(id, input, params, screening_binding)
}
fn plotting_clock(input: &Input) -> Result<Vec<f64>, ScreeningError> {
    let mut ticks = Vec::with_capacity(input.timestamps.len());
    for value in &input.timestamps {
        ticks.push(match value {
            Timestamp::Utc(token) => clock::parse_utc(token)?,
            Timestamp::Seconds(value) => clock::float_tick(*value)?,
            Timestamp::Microseconds(value) => *value,
        });
    }
    let coordinates: Vec<f64> = ticks
        .iter()
        .map(|tick| clock::exact_ratio(*tick, 1_000_000))
        .collect::<Result<_, _>>()?;
    if !coordinates.windows(2).all(|pair| pair[0] < pair[1])
        || !coordinates
            .iter()
            .zip(&ticks)
            .all(|(value, tick)| clock::float_tick(*value) == Ok(*tick))
    {
        return Err(native::error::Error::new("unsupported_clock", "/timeline/timestamps", "Exact source clock has no unique absolute binary64 plotting representation; use evaluate_exact"));
    }
    Ok(coordinates)
}
/// Normal plotting result. Native validation/evaluation precedes any plotting-only refusal.
pub fn evaluate_for_plot(
    id: &str,
    input: &Input,
    params: Option<&Value>,
    screening_binding: &Value,
) -> Result<RuleOutput, ScreeningError> {
    let mut actual = evaluate_exact(id, input, params, screening_binding)?;
    let coordinates = plotting_clock(input)?;
    actual["timeline"] =
        json!({"timestamps":coordinates,"raw":actual["raw"],"confirmed":actual["confirmed"]});
    actual["diagnostics"] = json!({});
    let source = actual["sourceSummary"].clone();
    let mut output: RuleOutput = serde_json::from_value(actual)
        .map_err(|error| native::error::Error::new("invalid_output", "", &error.to_string()))?;
    output.source_summary = Some(source); // Explicit JSON null survives the common Option envelope.
    Ok(output)
}
