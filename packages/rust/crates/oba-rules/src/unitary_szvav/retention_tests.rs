//! Regression comparisons against the frozen pre-retention fold and bank.
use super::{admission, arithmetic::Number, bank::Bank, fold, retention, retention_reference_bank};
use serde_json::{json, Value};
use std::{collections::VecDeque, fs, path::PathBuf};

fn exact(left: Number, right: Number) {
    match (left, right) {
        (Number::Known(a), Number::Known(b)) => assert_eq!(a.to_bits(), b.to_bits()),
        (a, b) => assert_eq!(a, b),
    }
}
#[test]
fn expired_bank_matches_frozen_arithmetic_at_every_cut() {
    for window in [
        0.,
        0.5,
        59.5,
        60.,
        90.25,
        300.,
        1e15,
        f64::MAX,
        f64::INFINITY,
        f64::NAN,
    ] {
        let mut old = retention_reference_bank::Bank::default();
        let mut new = Bank::default();
        for row in 0..256 {
            let now = row as f64 * 60.;
            if row == 77 || row == 109 {
                old.reset();
                new.reset();
            }
            new.expire(now, window);
            let value = match row % 11 {
                0 => Some(-0.),
                1 => Some(0.),
                2 => Some(f64::MAX / 4.),
                3 => Some(-f64::MAX / 4.),
                4 => None,
                _ => Some(row as f64 - 100.),
            };
            for offset in [0., 0.125, 30., 59.75] {
                exact(
                    old.mean(now + offset, window, value),
                    new.mean(now + offset, window, value),
                );
            }
            old.hold(now, now + 60., value);
            new.hold(now, now + 60., value);
        }
    }
}
#[test]
fn transition_expiry_preserves_left_open_count_and_separate_baseline() {
    let mut old = Vec::new();
    let mut new = VecDeque::new();
    let baseline = 0.;
    for row in 0..512 {
        let now = row as f64 * 60.;
        old.push(now);
        new.push_back(now);
        retention::expire_transitions(&mut new, now);
        for offset in [0., 0.125, 30., 59.75] {
            let at = now + offset;
            let count = |xs: Vec<f64>| {
                xs.into_iter()
                    .filter(|t| *t > at - 3600. && *t <= at)
                    .count()
            };
            assert_eq!(count(old.clone()), count(new.iter().copied().collect()));
            assert_eq!(at - baseline >= 3600., row >= 60);
        }
        assert!(new.len() <= 60);
    }
    let before = new.clone();
    retention::expire_transitions(&mut new, f64::INFINITY);
    retention::expire_transitions(&mut new, f64::NAN);
    assert_eq!(before, new);
}
fn compare_fold(id: &str, raw: &str) {
    let old = super::retention_reference_fold::evaluate(id, admission::admit(id, raw).unwrap());
    let new = serde_json::to_value(fold::evaluate(id, admission::admit(id, raw).unwrap())).unwrap();
    assert_eq!(
        serde_json::to_vec(&old).unwrap(),
        serde_json::to_vec(&new).unwrap(),
        "{id}"
    );
}
fn cases() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR"))
        .join("_generated/test-fixtures/docs/unitary-native/_generated/szvav-hand-v2/cases")
}
#[test]
fn all_frozen_native_success_cases_match_original_full_fold() {
    let mut count = 0;
    for entry in fs::read_dir(cases()).unwrap() {
        let entry = entry.unwrap();
        let path = entry.path().join("request.json");
        if !path.is_file() {
            continue;
        }
        let id = format!(
            "g36.szvav.{}",
            entry
                .file_name()
                .to_str()
                .unwrap()
                .split('-')
                .next()
                .unwrap()
        );
        let raw = fs::read_to_string(path).unwrap();
        if admission::admit(&id, &raw).is_ok() {
            compare_fold(&id, &raw);
            count += 1;
        }
    }
    assert!(count >= 200, "success corpus unexpectedly reduced: {count}");
}
#[test]
fn dense_state_changes_resets_and_internal_controls_match_original_full_fold() {
    let mut base: Value = serde_json::from_str(
        &fs::read_to_string(cases().join("fc04-defaults/request.json")).unwrap(),
    )
    .unwrap();
    for gap in [false, true] {
        let n = 280;
        base["timestampsUtc"] = json!((0..n)
            .map(|i| {
                let minute = i + usize::from(gap && i >= 140);
                format!("1970-01-01T{:02}:{:02}:00Z", minute / 60, minute % 60)
            })
            .collect::<Vec<_>>());
        for (key, values) in base["columns"].as_object_mut().unwrap() {
            let initial = values[0].clone();
            *values = json!((0..n)
                .map(|i| match key.as_str() {
                    "H" => json!(if i % 2 == 0 { 100 } else { 0 }),
                    "D" => json!(if i % 2 == 0 { 20 } else { 50 }),
                    "mode" => json!(0),
                    "proof" if i == 100 => Value::Null,
                    "M" if i == 160 => Value::Null,
                    _ => initial.clone(),
                })
                .collect::<Vec<_>>());
        }
        base["parameters"] = json!({"modeDelaySeconds":1800.125,"alarmDelaySeconds":30.5,
            "testModeStartedAt":330.25,"testModeDurationSeconds":60.125});
        compare_fold("g36.szvav.fc04", &base.to_string());
    }
}
