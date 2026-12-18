use super::*;
use crate::{describe, evaluate, Inputs};
use allocation_counter::{measure, AllocationInfo};
use std::{collections::BTreeMap, hint::black_box};
fn empty(info: AllocationInfo) {
    assert_eq!(info.count_total, 0, "{info:?}");
    assert_eq!(info.count_current, 0, "{info:?}");
    assert_eq!(info.bytes_total, 0, "{info:?}");
    assert_eq!(info.bytes_current, 0, "{info:?}");
}
fn sample(id: &str, timestamp: f64) -> Sample {
    let card = describe(id).unwrap();
    let mut values: BTreeMap<_, _> = card["roles"]["required"]
        .as_array()
        .unwrap()
        .iter()
        .map(|role| (role["name"].as_str().unwrap().to_owned(), Some(1.)))
        .collect();
    if let Some(mode) = card["pipeline"]["modeChangeSuppression"]["lastChangedRole"].as_str() {
        values.insert(mode.into(), Some(-10000.));
    }
    Sample { timestamp, values }
}
fn ids() -> Vec<String> {
    (1..=15)
        .map(|i| format!("g36.mzvav.fc{i:02}"))
        .chain(["oba.sensor.flatline".into()])
        .collect()
}
#[test]
fn safe_counter_detects_both_allocation_and_preexisting_deallocation() {
    let allocating = measure(|| {
        let value = black_box(vec![0u8; 8]);
        black_box(&value);
    });
    assert!(allocating.count_total > 0 && allocating.bytes_total > 0);
    assert_eq!(allocating.count_current, 0);
    let existing = black_box(vec![0u8; 8]);
    let freeing = measure(|| drop(existing));
    assert_eq!(freeing.count_total, 0);
    assert!(freeing.count_current < 0 && freeing.bytes_current < 0);
    empty(measure(|| {
        black_box(42);
    }));
}
#[test]
fn all_sixteen_dense_borrowed_native_folds_have_no_heap_operations() {
    for id in ids() {
        let mut state = PreparedRuleState::new(&id, &Params::new(), 1024).unwrap();
        let mut row = sample(&id, 0.);
        let mut results = Vec::with_capacity(1024);
        let info = measure(|| {
            for i in 0..1024 {
                row.timestamp = f64::from(i) * 0.000001;
                results.push(state.try_step_ref(black_box(&row)));
            }
        });
        empty(info);
        assert!(results.iter().all(Result::is_ok), "{id}");
        assert_eq!(state.accepted(), 1024);
        assert_eq!(state.remaining(), 0);
        let before = state.finish();
        row.timestamp = 1.;
        let mut refused = None;
        empty(measure(|| refused = Some(state.try_step_ref(&row))));
        assert_eq!(refused.unwrap(), Err(PreparedStepError::CapacityExceeded));
        assert_eq!(state.finish(), before, "{id}");
    }
}
#[test]
fn timestamp_then_capacity_refusals_are_nonallocating_and_atomic() {
    for id in ids() {
        let mut state = PreparedRuleState::new(&id, &Params::new(), 1).unwrap();
        let mut row = sample(&id, 0.);
        let mut first = None;
        empty(measure(|| first = Some(state.try_step_ref(&row))));
        assert!(first.unwrap().is_ok());
        let snapshot = state.finish();
        for (time, expected) in [
            (f64::NAN, PreparedStepError::NonFiniteTimestamp),
            (f64::INFINITY, PreparedStepError::NonFiniteTimestamp),
            (0., PreparedStepError::NonIncreasingTimestamp),
            (-1., PreparedStepError::NonIncreasingTimestamp),
            (1., PreparedStepError::CapacityExceeded),
        ] {
            row.timestamp = time;
            let mut result = None;
            empty(measure(|| result = Some(state.try_step_ref(&row))));
            assert_eq!(result.take().unwrap(), Err(expected));
            assert_eq!(state.accepted(), 1);
            assert_eq!(state.finish(), snapshot);
        }
        let mut zero = PreparedRuleState::new(&id, &Params::new(), 0).unwrap();
        row.timestamp = 0.;
        let mut result = None;
        empty(measure(|| result = Some(zero.try_step_ref(&row))));
        assert_eq!(
            result.take().unwrap(),
            Err(PreparedStepError::CapacityExceeded)
        );
        row.timestamp = f64::NAN;
        empty(measure(|| result = Some(zero.try_step_ref(&row))));
        assert_eq!(
            result.take().unwrap(),
            Err(PreparedStepError::NonFiniteTimestamp)
        );
        assert_eq!(zero.accepted(), 0);
    }
}
#[test]
fn all_three_real_interior_cuts_fit_initial_capacity_and_keep_snapshot_ownership() {
    let id = "g36.mzvav.fc01";
    let params = Params::from([
        ("testModeStartedAt".into(), 60.),
        ("testModeDurationSeconds".into(), 120.),
        ("modeDelaySeconds".into(), 300.),
        ("smoothingSeconds".into(), 0.),
        ("confirmationSeconds".into(), 0.),
    ]);
    let mut state = PreparedRuleState::new(id, &params, 2).unwrap();
    let mut row = sample(id, 0.);
    row.values
        .insert("zone_group_mode_last_changed_at".into(), Some(-60.));
    let mut result = None;
    empty(measure(|| result = Some(state.try_step_ref(&row))));
    assert!(result.take().unwrap().is_ok());
    let first = state.finish();
    row.timestamp = 300.;
    empty(measure(|| result = Some(state.try_step_ref(&row))));
    assert!(result.take().unwrap().is_ok());
    let final_output = state.finish();
    assert_eq!(first.timeline.timestamps, [0.]);
    assert_eq!(
        final_output.timeline.timestamps,
        [0., 60., 180., 240., 300.]
    );
    let input = Inputs {
        timestamps: vec![0., 300.],
        columns: row
            .values
            .iter()
            .map(|(key, value)| (key.clone(), vec![*value; 2]))
            .collect(),
    };
    assert_eq!(final_output, evaluate(id, &input, &params).unwrap());
}
#[test]
fn checked_capacity_and_legacy_string_adapters_remain_explicit() {
    assert!(PreparedRuleState::new(
        "oba.sensor.flatline",
        &Params::new(),
        usize::MAX / (MAX_CONTROL_EVENTS + 1) + 1
    )
    .err()
    .unwrap()
    .contains("capacity overflow"));
    for (id, message) in [
        ("oba.sensor.flatline", "Nonfinite timestamp"),
        (
            "g36.mzvav.fc02",
            "Stage timestamps must be finite and strictly increasing",
        ),
    ] {
        let mut state = RuleState::new(id, &Params::new()).unwrap();
        assert_eq!(state.step(sample(id, f64::NAN)).unwrap_err(), message);
    }
    let native = ids();
    for card in crate::metadata() {
        let id = card["id"].as_str().unwrap();
        if !native.iter().any(|known| known == id) {
            assert!(
                PreparedRuleState::new(id, &Params::new(), 1).is_err(),
                "{id}"
            );
        }
    }
}
