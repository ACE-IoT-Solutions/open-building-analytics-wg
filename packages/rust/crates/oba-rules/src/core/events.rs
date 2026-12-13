//! Small exact control-event schedule; at most three candidates exist per held interval.
use crate::Params;

pub(super) fn between(
    previous: f64,
    next: f64,
    parameters: &Params,
    changed_at: Option<f64>,
) -> ([f64; 3], usize) {
    let mut events = [0.; 3];
    let mut count = 0;
    let mut add = |timestamp| {
        if timestamp > previous && timestamp < next {
            events[count] = timestamp;
            count += 1;
        }
    };
    if let Some(start) = parameters
        .get("testModeStartedAt")
        .filter(|start| **start >= 0.)
    {
        add(*start);
        add(*start + parameters["testModeDurationSeconds"]);
    }
    if let Some(changed) = changed_at {
        add(changed + parameters["modeDelaySeconds"]);
    }
    events[..count].sort_unstable_by(f64::total_cmp);
    let mut unique = 0;
    for index in 0..count {
        if unique == 0 || events[index] != events[unique - 1] {
            events[unique] = events[index];
            unique += 1;
        }
    }
    (events, unique)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn only_strictly_interior_unique_control_events_are_emitted() {
        let parameters = Params::from([
            ("testModeStartedAt".into(), 60.),
            ("testModeDurationSeconds".into(), 120.),
            ("modeDelaySeconds".into(), 60.),
        ]);
        let (events, count) = between(0., 300., &parameters, Some(0.));
        assert_eq!(&events[..count], &[60., 180.]);
        let (events, count) = between(60., 180., &parameters, Some(0.));
        assert!(events[..count].is_empty());
    }
    #[test]
    fn historical_mode_expiry_and_disabled_test_create_no_events() {
        let parameters = Params::from([
            ("testModeStartedAt".into(), -1.),
            ("testModeDurationSeconds".into(), 7200.),
            ("modeDelaySeconds".into(), 1800.),
        ]);
        let (_, count) = between(10000., 10060., &parameters, Some(0.));
        assert_eq!(count, 0);
    }
}
