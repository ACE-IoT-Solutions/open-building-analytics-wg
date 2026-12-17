//! Handwritten source tuner selection, never a foreign or generated evaluator.
use super::{Error, Result};
use crate::openfdd_profile::{literals::Literal, numeric::Numeric};
#[derive(Clone, Copy, PartialEq)]
pub(super) enum Rule {
    Apr,
    Fan,
    Opt,
}
pub(super) struct Parameters {
    pub rule: Rule,
    pub approach: f64,
    pub excess: f64,
    pub slack: f64,
    pub require: f64,
    pub startup: usize,
    pub confirmation: Numeric,
}
pub(super) fn prepare(id: &str, poll: f64, raw: &[(String, f64)]) -> Result<Parameters> {
    let rule = match id {
        "CW-APR-1" => Rule::Apr,
        "CW-FAN-1" => Rule::Fan,
        "CW-OPT-1" => Rule::Opt,
        _ => return Err(Error::invalid("Unknown exact CW identity")),
    };
    if !poll.is_finite() || poll < 1.0 {
        return Err(Error::invalid("Finite poll_seconds >=1 required"));
    }
    if raw
        .iter()
        .map(|(key, _)| key)
        .collect::<std::collections::BTreeSet<_>>()
        .len()
        != raw.len()
    {
        return Err(Error::invalid("Typed tuner keys must be unique"));
    }
    let mut overrides = raw.to_vec();
    if let Some(index) = overrides
        .iter()
        .position(|(name, _)| name == "require_operational_gate")
    {
        let (_, value) = overrides.remove(index);
        if !overrides
            .iter()
            .any(|(name, _)| name == "require_run_proof")
        {
            overrides.push(("require_run_proof".into(), value));
        }
    }
    for retired in ["minimum_active_coverage_pct", "startup_delay_min"] {
        if overrides.iter().any(|(name, _)| name == retired) {
            return Err(Error::invalid("Retired source tuner"));
        }
    }
    if rule != Rule::Opt && overrides.iter().any(|(name, _)| name == "tower_fan_hi") {
        return Err(Error::invalid("Retired tower_fan_hi"));
    }
    let (mut approach, mut excess, mut slack, mut require, mut confirm) = (
        if rule == Rule::Apr {
            4.444444
        } else {
            3.888889
        },
        2.777778,
        1.111111,
        1.0,
        15.0,
    );
    for (name, value) in overrides {
        let (low, high) = match (rule, name.as_str()) {
            (Rule::Apr, "approach_max") => (2.777778, 8.333333),
            (Rule::Fan | Rule::Opt, "cw_approach") => (1.666667, 8.333333),
            (Rule::Fan, "excess_beyond_approach") => (1.111111, 11.111111),
            (Rule::Opt, "cw_slack") => (0.277778, 3.333333),
            (_, "confirm_min") => (0.0, 60.0),
            (_, "require_run_proof") => (0.0, 1.0),
            _ => return Err(Error::invalid("Unknown source tuner")),
        };
        if !value.is_finite() || value < low || value > high {
            return Err(Error::invalid("Source tuner outside finite range"));
        }
        match name.as_str() {
            "approach_max" | "cw_approach" => approach = value,
            "excess_beyond_approach" => excess = value,
            "cw_slack" => slack = value,
            "confirm_min" => confirm = value,
            _ => require = value,
        }
    }
    Ok(Parameters {
        rule,
        approach,
        excess,
        slack,
        require,
        startup: if rule == Rule::Opt {
            (600.0 / poll).ceil().max(1.0) as usize
        } else {
            0
        },
        confirmation: Literal::from_f64(confirm * 60.0)?.numeric()?,
    })
}
