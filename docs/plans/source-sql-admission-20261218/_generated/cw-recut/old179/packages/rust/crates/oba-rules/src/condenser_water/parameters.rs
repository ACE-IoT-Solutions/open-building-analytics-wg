//! Typed source parameters and explicit canonical-SI routes, no hidden aliases.
use super::{json, units, Error, Result};
use serde_json::Value;
pub(super) struct Parameters {
    pub approach_max: f64,
    pub cw_approach: f64,
    pub excess: f64,
    pub slack: f64,
    pub poll: f64,
    pub confirm_seconds: f64,
    pub startup_minutes: f64,
    pub require_operational: f64,
    pub require_run_proof: f64,
    pub minimum_active_pct: f64,
    pub minimum_valid: f64,
}
const SOURCE: [&str; 11] = [
    "approach_max",
    "cw_approach",
    "excess_beyond_approach",
    "cw_slack",
    "tower_fan_hi",
    "confirm_min",
    "require_operational_gate",
    "require_run_proof",
    "startup_delay_min",
    "minimum_active_coverage_pct",
    "min_valid_coverage",
];
const CANONICAL: [(&str, &str, &str); 10] = [
    ("approachMax", "approach_max", "identity"),
    ("cwApproach", "cw_approach", "identity"),
    ("excessBeyondApproach", "excess_beyond_approach", "identity"),
    ("cwSlack", "cw_slack", "identity"),
    ("confirmationSeconds", "confirm_min", "divide60"),
    ("startupSeconds", "startup_delay_min", "divide60"),
    (
        "requireOperationalGate",
        "require_operational_gate",
        "identity",
    ),
    ("requireRunProof", "require_run_proof", "identity"),
    (
        "minimumActiveCoverage",
        "minimum_active_coverage_pct",
        "multiply100",
    ),
    ("minimumValidCoverage", "min_valid_coverage", "identity"),
];
pub(super) fn prepare(value: &Value) -> Result<Parameters> {
    json::closed(
        value,
        &["adapter", "pollSeconds", "overrides"],
        "parameters",
        "/parameterization",
    )?;
    let canonical = match value["adapter"].as_str() {
        Some("canonical-si-v1") => true,
        Some("source-parameters-v1") => false,
        _ => {
            return Err(Error::new(
                "parameters",
                "/parameterization/adapter",
                "Unknown parameter adapter.",
            ))
        }
    };
    let poll = units::finite(
        &value["pollSeconds"],
        "parameters",
        "/parameterization/pollSeconds",
    )?;
    if canonical && poll <= 0.0 {
        return Err(Error::new(
            "parameters",
            "/parameterization/pollSeconds",
            "Canonical cadence must be positive.",
        ));
    }
    let incoming = value["overrides"].as_object().ok_or_else(|| {
        Error::new(
            "parameters",
            "/parameterization/overrides",
            "Unknown parameter field.",
        )
    })?;
    if incoming.keys().any(|name| {
        if canonical {
            !CANONICAL.iter().any(|(key, _, _)| name == key)
        } else {
            !SOURCE.contains(&name.as_str())
        }
    }) {
        return Err(Error::new(
            "parameters",
            "/parameterization/overrides",
            "Unknown parameter field.",
        ));
    }
    let mut fields = std::collections::BTreeMap::new();
    if canonical {
        for (name, target, operation) in CANONICAL {
            if let Some(raw) = incoming.get(name) {
                let path = format!("/parameterization/overrides/{name}");
                let number = units::finite(raw, "parameters", &path)?;
                fields.insert(target, units::operation(operation, number, &path)?);
            }
        }
    } else {
        for name in SOURCE {
            if let Some(raw) = incoming.get(name) {
                fields.insert(
                    name,
                    units::finite(
                        raw,
                        "parameters",
                        &format!("/parameterization/overrides/{name}"),
                    )?,
                );
            }
        }
    }
    let get = |name, default| fields.get(name).copied().unwrap_or(default);
    let old = get("require_operational_gate", 1.0);
    Ok(Parameters {
        approach_max: get("approach_max", 4.444444),
        cw_approach: get("cw_approach", 3.888889),
        excess: get("excess_beyond_approach", 2.777778),
        slack: get("cw_slack", 1.111111),
        poll,
        confirm_seconds: get("confirm_min", 15.0) * 60.0,
        startup_minutes: get("startup_delay_min", 10.0),
        require_operational: old,
        require_run_proof: get("require_run_proof", old),
        minimum_active_pct: get("minimum_active_coverage_pct", 5.0),
        minimum_valid: get("min_valid_coverage", 0.5),
    })
}
