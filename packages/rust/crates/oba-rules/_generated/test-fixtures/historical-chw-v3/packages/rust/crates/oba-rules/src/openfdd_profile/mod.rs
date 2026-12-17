//! Immutable PostgreSQL17 Source profile: native handwritten retrospective batch evaluation.
#![forbid(unsafe_code)]
mod binding;
pub mod clock;
mod diagnostics;
pub mod error;
mod fc4;
mod input;
pub mod literals;
pub mod numeric;
mod parameters;
mod predicates;
mod summary;
mod temporal;
pub use binding::{BINDINGS_SHA256, PROFILE_ID};
pub use error::{Error, Result};
pub use input::{Input, Timestamp};
use serde_json::{json, Value};
/// Canonical-SI overrides accept finite numerical JSON values only. No streaming contract.
pub fn evaluate(card: &Value, input: &Input, overrides: Option<&Value>) -> Result<Value> {
    evaluate_impl(card, input, overrides, false)
}
/// Additive execution evidence captured in the same native fold.
pub fn evaluate_with_diagnostics(
    card: &Value,
    input: &Input,
    overrides: Option<&Value>,
) -> Result<Value> {
    evaluate_impl(card, input, overrides, true)
}
fn evaluate_impl(
    card: &Value,
    input: &Input,
    overrides: Option<&Value>,
    capture: bool,
) -> Result<Value> {
    let profile = binding::bind(card)?;
    let p = parameters::resolve(profile, overrides)?;
    let history = input::normalize(profile, input)?;
    if capture {
        for row in &history.rows {
            row.enable_trace();
        }
    }
    let mut derived = serde_json::Map::new();
    let mut summary_capture = Value::Null;
    let mut captured_ready = None;
    let id = profile["sourceRuleId"].as_str().expect("source id");
    let enabled = p.get("require_run_proof") >= 0.5;
    let fans: Vec<_> = history.rows.iter().map(temporal::own_fan).collect();
    let proof: Vec<_> = history
        .rows
        .iter()
        .map(|r| r.get("operating_status").copied().flatten())
        .collect();
    let proven: Vec<_> = proof
        .iter()
        .map(|v| !enabled || v.is_some_and(|n| n > 0.05))
        .collect();
    let (raw, mode_known, running, active) = if id == "FC4" {
        let (raw, known, on) = fc4::evaluate(&history, &fans, &p, capture.then_some(&mut derived));
        let running = fans
            .iter()
            .zip(&known)
            .zip(&on)
            .map(|((f, k), o)| *f == Some(true) && *k && *o)
            .collect::<Vec<_>>();
        (raw, known, running, proven.clone())
    } else {
        let ready = temporal::readiness(&fans, id, &p);
        let mut raw = Vec::with_capacity(history.rows.len());
        for (i, row) in history.rows.iter().enumerate() {
            raw.push(
                proven[i]
                    && ready[i]
                    && predicates::evaluate(id, row, &p).map_err(|e| e.at(format!("/rows/{i}")))?,
            );
        }
        captured_ready = Some(ready);
        let running = fans.iter().map(|f| *f == Some(true)).collect();
        let active = fans
            .iter()
            .zip(&proven)
            .map(|(f, v)| f.is_some() && *v)
            .collect();
        (raw, vec![true; history.rows.len()], running, active)
    };
    let holds: Vec<_> = history
        .intervals
        .iter()
        .zip(&mode_known)
        .map(|((d, _), k)| if *k { *d } else { 0 })
        .collect();
    let confirmed = temporal::confirm(&raw, &holds, &history, &p);
    let own_bound = history.rows.iter().any(|r| {
        r.get("supply_fan_operating_status")
            .copied()
            .flatten()
            .is_some()
            || r.get("supply_fan_command").copied().flatten().is_some()
    });
    let resolved_bound = proof.iter().any(Option::is_some);
    let no_proof = (enabled && !resolved_bound) || !own_bound;
    let (common, source) = summary::summarize(
        &holds,
        &active,
        &confirmed,
        &running,
        no_proof,
        capture.then_some(&mut summary_capture),
    )?;
    let mut result = json!({"profileId":PROFILE_ID,"raw":raw,"confirmed":confirmed,"summary":common,"sourceSummary":source});
    if capture {
        let (diagnostics, execution) = diagnostics::evidence(diagnostics::Capture {
            profile,
            history: &history,
            p: &p,
            fans: &fans,
            proven: &proven,
            active: &active,
            ready: captured_ready.as_deref(),
            holds: &holds,
            derived,
            summary: summary_capture,
        })?;
        result["diagnostics"] = diagnostics;
        result["sourceExecution"] = execution;
    }
    Ok(result)
}
