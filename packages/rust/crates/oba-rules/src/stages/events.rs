use super::Plan;
use crate::control_events::MAX_CONTROL_EVENTS;
pub(super) fn between(
    plan: &Plan,
    previous: f64,
    next: f64,
    mode_changed: Option<f64>,
) -> ([f64; MAX_CONTROL_EVENTS], usize) {
    let mut result = [0.; MAX_CONTROL_EVENTS];
    let mut count = 0;
    let mut add = |time: f64| {
        if previous < time && time < next {
            result[count] = time;
            count += 1;
        }
    };
    if let Some(test) = plan.config.test_mode.filter(|test| test.started_at >= 0.) {
        add(test.started_at);
        add(test.started_at + test.duration_seconds);
    }
    if let Some(mode) = &plan.config.mode_change {
        if let Some(changed) = mode_changed {
            add(changed + mode.seconds);
        }
    }
    result[..count].sort_unstable_by(f64::total_cmp);
    let mut unique = 0;
    for index in 0..count {
        if unique == 0 || result[index] != result[unique - 1] {
            result[unique] = result[index];
            unique += 1;
        }
    }
    (result, unique)
}
