//! PRIVATE source numeric quality assessment. Normalization stays OFF.
use super::{
    decimal,
    quality_policy::{self as policy, BOUNDS, COMMAND, POSITION, SENTINELS, STATUS},
};
use std::collections::BTreeMap;
type NumericError = crate::openfdd_profile::error::Error;

pub(crate) struct RoleQuality {
    pub role: String,
    pub valid: Vec<bool>,
    pub reasons: Vec<&'static str>,
    pub good: usize,
    pub bad: usize,
    pub coverage: f64,
    pub reason_counts: BTreeMap<&'static str, usize>,
    pub first: Option<usize>,
    pub last: Option<usize>,
    pub confidence: f64,
}

pub(crate) struct FrameQuality {
    pub roles: Vec<RoleQuality>,
    pub good: usize,
    pub bad: usize,
    pub coverage: f64,
    pub reason_counts: BTreeMap<&'static str, usize>,
    pub first: Option<usize>,
    pub last: Option<usize>,
    pub confidence: f64,
}

pub(crate) fn assess_role(role: &str, values: &[Option<f64>]) -> Result<RoleQuality, NumericError> {
    let group = policy::family(role);
    let status = matches!(group.as_str(), "status" | "command")
        || STATUS.contains(&group.as_str())
        || COMMAND.contains(&group.as_str());
    let bound = BOUNDS.iter().find(|(name, _, _)| *name == group);
    let mut valid = Vec::with_capacity(values.len());
    let mut reasons = Vec::with_capacity(values.len());
    for value in values {
        let reason = if let Some(value) = value.filter(|value| !value.is_nan()) {
            if SENTINELS.contains(&value) {
                "SENTINEL"
            } else if status {
                if (COMMAND.contains(&group.as_str()) || role.ends_with("-cmd"))
                    && !(0.0..=100.0).contains(&value)
                {
                    "OUT_OF_RANGE"
                } else {
                    ""
                }
            } else if let Some((_, low, high)) = bound {
                let position = POSITION.contains(&group.as_str())
                    || ["valve", "damper_position", "speed"]
                        .iter()
                        .any(|name| group.contains(name));
                if position {
                    if !(0.0..=100.0).contains(&value) {
                        "OUT_OF_RANGE"
                    } else {
                        ""
                    }
                } else if ["flow", "power", "current"]
                    .iter()
                    .any(|end| group.ends_with(end))
                    && value < 0.0
                {
                    "IMPOSSIBLE_FOR_ROLE"
                } else if value < *low || value > *high {
                    "OUT_OF_RANGE"
                } else {
                    ""
                }
            } else {
                ""
            }
        } else {
            "NULL"
        };
        valid.push(reason.is_empty());
        reasons.push(reason);
    }
    let good = valid.iter().filter(|value| **value).count();
    let mut counts = BTreeMap::new();
    for code in &reasons {
        if !code.is_empty() {
            *counts.entry(*code).or_insert(0) += 1;
        }
    }
    let coverage = good as f64 / values.len().max(1) as f64;
    let share = *counts.get("SENTINEL").unwrap_or(&0) as f64 / values.len().max(1) as f64;
    let confidence = (coverage * (1.0 - 0.5 * share)).clamp(0.0, 1.0);
    Ok(RoleQuality {
        role: role.into(),
        first: valid.iter().position(|value| *value),
        last: valid.iter().rposition(|value| *value),
        good,
        bad: valid.len() - good,
        valid,
        reasons,
        coverage: decimal::round(coverage, 4)?,
        reason_counts: counts,
        confidence: decimal::round(confidence, 4)?,
    })
}

pub(crate) fn assess_frame(
    roles: Vec<RoleQuality>,
    rows: usize,
) -> Result<FrameQuality, NumericError> {
    let (mut good, mut bad) = (0, 0);
    let mut counts = BTreeMap::new();
    let mut any = vec![false; rows];
    let mut confidence = 1.0f64;
    for role in &roles {
        assert_eq!(role.valid.len(), rows, "validated source columns");
        good += role.good;
        bad += role.bad;
        confidence = confidence.min(role.confidence);
        for (code, count) in &role.reason_counts {
            *counts.entry(*code).or_insert(0) += count;
        }
        for (any, valid) in any.iter_mut().zip(&role.valid) {
            *any |= *valid;
        }
    }
    Ok(FrameQuality {
        roles,
        good,
        bad,
        coverage: decimal::round(good as f64 / (good + bad).max(1) as f64, 4)?,
        reason_counts: counts,
        first: any.iter().position(|value| *value),
        last: any.iter().rposition(|value| *value),
        confidence: decimal::round(confidence, 4)?,
    })
}
