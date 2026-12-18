//! Exact control-event schedule with at most three stack-stored candidates.
use crate::control_events::MAX_CONTROL_EVENTS;
pub(super) fn between(
    previous: f64,
    next: f64,
    test: Option<(f64, f64)>,
    mode_expiry: Option<f64>,
) -> ([f64; MAX_CONTROL_EVENTS], usize) {
    let mut events = [0.; MAX_CONTROL_EVENTS];
    let mut count = 0;
    let mut add = |timestamp| {
        if timestamp > previous && timestamp < next {
            events[count] = timestamp;
            count += 1;
        }
    };
    if let Some((start, duration)) = test.filter(|(start, _)| *start >= 0.) {
        add(start);
        add(start + duration);
    }
    if let Some(expiry) = mode_expiry {
        add(expiry);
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
        let (events, count) = between(0., 300., Some((60., 120.)), Some(60.));
        assert_eq!(&events[..count], &[60., 180.]);
        let (events, count) = between(60., 180., Some((60., 120.)), Some(60.));
        assert!(events[..count].is_empty());
    }
    #[test]
    fn historical_mode_expiry_and_disabled_test_create_no_events() {
        assert_eq!(
            between(10000., 10060., Some((-1., 7200.)), Some(1800.)).1,
            0
        );
    }
}
