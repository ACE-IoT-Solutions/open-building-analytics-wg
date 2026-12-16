//! Handwritten adapters from original renderer control order and explicit wire route.
use super::{
    json::{closed, finite, required, Node},
    Error, Result,
};
use crate::openfdd_profile::{literals::Literal, numeric::Numeric};
const NAMES: [&str; 5] = [
    "confirm_min",
    "min_oa_frac",
    "oa_min_margin_pct",
    "oat_rat_guard",
    "require_run_proof",
];
const DEFAULTS: [f64; 5] = [15.0, 15.0, 5.0, 1.222222, 1.0];
const LOW: [f64; 5] = [0.0, 5.0, 0.0, 0.277778, 0.0];
const HIGH: [f64; 5] = [60.0, 40.0, 20.0, 3.333333, 1.0];
const NOTE: &str = "#1671: one user-facing timer per rule. The startup and mode-change delays, the active-coverage floor, the retired operational gate, join and gap plumbing are fixed internal constants (internal_constants; the shipped defaults, so results do not change). A saved value for a retired key is ignored when read and reported as a migration; new saves reject it.";
pub(super) struct Parameters {
    pub minimum: f64,
    pub margin: f64,
    pub guard: f64,
    pub require: f64,
    pub startup: usize,
    pub confirmation: Numeric,
    #[expect(
        dead_code,
        reason = "Parameters.literal is retained for the unchanged private source-format witness; production uses its numeric confirmation."
    )]
    pub literal: String,
}
fn source(message: String) -> Error {
    Error::new("source_parameters", "/parameterization/overrides", message)
}
fn poll(value: &Node, path: &str) -> Result<f64> {
    let number = finite(value, "parameters", path)?;
    if number < 1.0 {
        return Err(Error::new(
            "parameters",
            path,
            "poll_seconds must be finite and >= 1",
        ));
    }
    Ok(number)
}
fn source_controls(node: &Node) -> Result<[f64; 5]> {
    let Node::Object(items) = node else {
        return Err(Error::new(
            "parameters",
            "/parameterization/overrides",
            "Expected ordered source tuner object",
        ));
    };
    let mut entries = items.clone();
    if let Some(index) = entries
        .iter()
        .position(|(name, _)| name == "require_operational_gate")
    {
        let (_, value) = entries.remove(index);
        if !entries.iter().any(|(name, _)| name == "require_run_proof") {
            entries.push(("require_run_proof".into(), value));
        }
    }
    for old in ["startup_delay_min", "minimum_active_coverage_pct"] {
        if entries.iter().any(|(name, _)| name == old) {
            return Err(source(format!("OA-1.{old} was retired: {NOTE}")));
        }
    }
    let mut selected = DEFAULTS;
    for (name, value) in entries {
        let Some(index) = NAMES.iter().position(|key| *key == name) else {
            return Err(source(format!(
                "Unknown tuner {name} for OA-1; use catalog keys (confirm_min is minutes)"
            )));
        };
        let number = finite(&value, "source_parameters", "")
            .map_err(|_| source(format!("{name} must be a finite number")))?;
        if !(LOW[index]..=HIGH[index]).contains(&number) {
            return Err(source(format!(
                "{name} outside [{:?}, {:?}]",
                LOW[index], HIGH[index]
            )));
        }
        selected[index] = number;
    }
    Ok(selected)
}
pub(super) fn prepare(node: &Node) -> Result<Parameters> {
    let (poll_seconds, selected) = match node.get("adapter").and_then(Node::string) {
        Some("source-tuner-v1") => {
            closed(
                node,
                &["adapter", "pollSeconds", "overrides"],
                &[],
                "parameters",
                "/parameterization",
            )?;
            let poll_seconds = poll(
                required(
                    node,
                    "pollSeconds",
                    "parameters",
                    "/parameterization/pollSeconds",
                )?,
                "/parameterization/pollSeconds",
            )?;
            let selected = source_controls(required(
                node,
                "overrides",
                "parameters",
                "/parameterization/overrides",
            )?)?;
            (poll_seconds, selected)
        }
        Some("canonical-v1") => {
            closed(
                node,
                &["adapter", "values"],
                &[],
                "parameters",
                "/parameterization",
            )?;
            let values = required(node, "values", "parameters", "/parameterization/values")?;
            let names = [
                "pollSeconds",
                "confirmationSeconds",
                "minimumOutdoorAirPercent",
                "minimumMarginPercentPoints",
                "outdoorReturnGuardK",
                "requireRunProof",
            ];
            closed(
                values,
                &[],
                &names,
                "parameters",
                "/parameterization/values",
            )?;
            let defaults = [300.0, 900.0, 15.0, 5.0, 1.222222, 1.0];
            let low = [1.0, 0.0, 5.0, 0.0, 0.277778, 0.0];
            let high = [f64::MAX, 3600.0, 40.0, 20.0, 3.333333, 1.0];
            let mut selected = defaults;
            for (index, name) in names.iter().enumerate() {
                if let Some(value) = values.get(name) {
                    selected[index] = finite(
                        value,
                        "parameters",
                        &format!("/parameterization/values/{name}"),
                    )?;
                }
                if !(low[index]..=high[index]).contains(&selected[index]) {
                    return Err(Error::new(
                        "parameters",
                        &format!("/parameterization/values/{name}"),
                        "Canonical parameter outside range",
                    ));
                }
            }
            // Preserve this binary64 route, including allowed rounding to0.
            (
                selected[0],
                [
                    selected[1] / 60.0,
                    selected[2],
                    selected[3],
                    selected[4],
                    selected[5],
                ],
            )
        }
        _ => {
            return Err(Error::new(
                "parameters",
                "/parameterization/adapter",
                "Unknown parameter adapter",
            ))
        }
    };
    let literal = Literal::from_f64(selected[0] * 60.0).map_err(Error::source)?;
    Ok(Parameters {
        minimum: selected[1],
        margin: selected[2],
        guard: selected[3],
        require: selected[4],
        startup: (600.0 / poll_seconds).ceil().max(1.0) as usize,
        confirmation: literal.numeric().map_err(Error::source)?,
        literal: literal.text,
    })
}
