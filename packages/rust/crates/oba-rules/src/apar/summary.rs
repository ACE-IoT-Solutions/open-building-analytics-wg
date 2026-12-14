//! Only admitted 60-second forward intervals contribute to the APAR summary.

use crate::Summary;

pub(super) fn summarize(
    times: &[f64],
    active: &[bool],
    raw: &[Option<bool>],
    confirmed: &[Option<bool>],
    reasons: &[Option<&str>],
) -> Summary {
    let mut result = Summary {
        status: "not_assessed".into(),
        reason: None,
        active_seconds: 0.0,
        covered_seconds: 0.0,
        fault_seconds: 0.0,
    };
    if times.is_empty() {
        result.reason = Some("no_data".into());
        return result;
    }
    let mut admitted = 0.0;
    let mut seen = std::collections::BTreeSet::new();
    for index in 0..times.len().saturating_sub(1) {
        if times[index + 1] - times[index] != 60.0 {
            continue;
        }
        admitted += 60.0;
        if let Some(reason) = reasons[index] {
            seen.insert(reason);
        }
        if !active[index] {
            continue;
        }
        result.active_seconds += 60.0;
        if raw[index].is_some() && confirmed[index].is_some() {
            result.covered_seconds += 60.0;
        }
        if confirmed[index] == Some(true) {
            result.fault_seconds += 60.0;
        }
    }
    if admitted == 0.0 {
        result.reason = Some("no_active_time".into());
    } else if result.fault_seconds > 0.0 {
        result.status = "fault".into();
    } else if result.covered_seconds > 0.0 {
        result.status = "pass".into();
    } else {
        let order: &[&str] = if result.active_seconds > 0.0 {
            &[
                "unrepresentable_arithmetic",
                "unknown_context",
                "missing_required_input",
                "input_ineligible",
                "occupancy_delay",
                "mode_delay",
                "transition_window_warmup",
                "no_coverage",
            ]
        } else {
            &[
                "unknown_occupancy",
                "unsupported_operating_mode",
                "unoccupied",
            ]
        };
        result.reason = Some(
            order
                .iter()
                .find(|reason| seen.contains(**reason))
                .copied()
                .unwrap_or(if result.active_seconds > 0.0 {
                    "no_coverage"
                } else {
                    "no_active_time"
                })
                .into(),
        );
    }
    result
}
