//! Dedicated source-faithful CHW-1 aggregate facade. Production admission is separate.
mod binding;
mod engine;
mod error;
mod gate;
mod input;
mod json;
mod parameters;
mod summary;
#[cfg(test)]
mod tests;
pub use error::ChilledWaterError;
use ChilledWaterError as Error;
type Result<T> = std::result::Result<T, Error>;
/// Exact named SQL-primary aggregate profile, never selected from untrusted payload.
pub const PROFILE: &str = "openfdd-chw-low-dt-postgres-16b34032-v1";
/// Exact CHW-1 rule selector.
pub const RULE: &str = "openfdd.chw-1";
/// Inspect fixed actual physical metadata before caller selector/payload.
pub fn preflight(selector: &str) -> Result<()> {
    gate::ensure_available()?;
    selector_check(selector)
}
fn selector_check(selector: &str) -> Result<()> {
    if selector != RULE {
        return Err(Error::new(
            "rule_identity",
            "",
            "Expected exact CHW-1 selector.",
        ));
    }
    Ok(())
}
/// Evaluate untouched UTF8 JSON only after named physical/resource qualification.
pub fn evaluate_raw(selector: &str, raw: &[u8]) -> Result<serde_json::Value> {
    preflight(selector)?;
    evaluate(raw)
}
fn convert(value: f64, index: usize, path: &str) -> Result<f64> {
    let result = match index {
        0 | 1 => value - 273.15,
        6 => value / 1000.0,
        7 => value * 1000.0,
        _ => value,
    };
    if !result.is_finite() {
        return Err(Error::new(
            "unit_conversion",
            path,
            "Unit conversion is not finite.",
        ));
    }
    Ok(result)
}
fn evaluate(raw: &[u8]) -> Result<serde_json::Value> {
    let root = json::parse(raw)?;
    if !matches!(root, json::Node::Object(_)) {
        return Err(Error::new(
            "request_shape",
            "",
            "Expected source-history object.",
        ));
    }
    let mut input = input::prepare(&root)?;
    let parameters = root.get("parameterization").unwrap();
    json::closed(
        parameters,
        &["adapter", "pollSeconds", "overrides"],
        &[],
        "source_parameters",
        "/parameterization",
    )?;
    if parameters.get("adapter").and_then(json::Node::string) != Some("source-tuner-v1") {
        return Err(Error::new(
            "source_parameters",
            "/parameterization/adapter",
            "Expected explicit source tuner adapter.",
        ));
    }
    let selected = json::Node::Object(vec![
        (
            "pollSeconds".into(),
            parameters.get("pollSeconds").unwrap().clone(),
        ),
        (
            "sourceTunerOverrides".into(),
            parameters.get("overrides").unwrap().clone(),
        ),
    ]);
    let params = parameters::prepare(&selected).map_err(|mut error| {
        error.path = error
            .path
            .replacen("/sourceTunerOverrides", "/parameterization/overrides", 1);
        if error.path == "/pollSeconds" {
            error.path = "/parameterization/pollSeconds".into();
        }
        error
    })?;
    // Admission/tuners precede every conversion; retain original row/role error coordinates.
    let mut groups = std::collections::BTreeMap::<Option<String>, Vec<input::Row>>::new();
    for item in &mut input.rows {
        if input.si {
            for (j, value) in item.row.cells.iter_mut().enumerate() {
                if let Some(number) = value {
                    *number = convert(*number, j, &item.paths[j])?;
                }
            }
        }
    }
    for item in input.rows {
        groups.entry(item.source).or_default().push(item.row);
    }
    let mut results = Vec::with_capacity(groups.len());
    for (source, mut rows) in groups {
        rows.sort_by_key(|row| row.tick);
        let aggregate = engine::evaluate(&source, &rows, &params)?;
        results.push(serde_json::json!({"equipmentId":input.bindings.get(&source).unwrap().hardware,"sourceEquipmentId":source,"aggregate":aggregate}));
    }
    if input.batch {
        Ok(serde_json::json!({"profileId":PROFILE,"groups":results}))
    } else {
        Ok(
            serde_json::json!({"profileId":PROFILE,"equipmentId":input.bindings.values().next().unwrap().hardware,"aggregate":results.first().map(|row|row["aggregate"].clone()).unwrap_or(serde_json::Value::Null)}),
        )
    }
}
#[cfg(test)]
fn evaluate_from_root(
    selector: &str,
    raw: &[u8],
    root: &std::path::Path,
) -> Result<serde_json::Value> {
    gate::from_root(root)?;
    selector_check(selector)?;
    evaluate(raw)
}
