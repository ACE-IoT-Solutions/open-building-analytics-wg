//! Expire only timestamps excluded from every remaining left-open hour.
use std::collections::VecDeque;
pub(super) fn expire_transitions(transitions: &mut VecDeque<f64>, now: f64) {
    let left = now - 3600.;
    if left.is_finite() {
        while transitions.front().is_some_and(|t| *t <= left) {
            transitions.pop_front();
        }
    }
}
