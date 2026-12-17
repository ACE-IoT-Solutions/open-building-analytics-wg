//! Representation parity against the frozen complete-Value serializers.
use super::{admission, evaluate_typed_candidate, owner, owner_reference};
use std::{fs, path::PathBuf};
#[test]
fn frozen_cases_have_identical_full_bytes_and_all_bounded_views() {
    let cases = PathBuf::from(env!("CARGO_MANIFEST_DIR"))
        .join("_generated/test-fixtures/docs/unitary-native/_generated/szvav-hand-v2/cases");
    let mut successes = 0;
    for entry in fs::read_dir(cases).unwrap() {
        let entry = entry.unwrap();
        let path = entry.path().join("request.json");
        if !path.is_file() {
            continue;
        }
        let name = entry.file_name();
        let id = format!(
            "g36.szvav.{}",
            name.to_str().unwrap().split('-').next().unwrap()
        );
        let raw = fs::read_to_string(path).unwrap();
        let Ok(value) = evaluate_typed_candidate(&id, &raw) else {
            continue;
        };
        let old_value =
            super::retention_reference_fold::evaluate(&id, admission::admit(&id, &raw).unwrap());
        let original = old_value.to_string();
        let old = owner_reference::SzvavResultOwner { value: old_value };
        let new = owner::SzvavResultOwner::from_test_output(value);
        assert_eq!(
            new.export_json(),
            original,
            "{id} {}",
            name.to_string_lossy()
        );
        assert_eq!(new.snapshot_json(), old.snapshot_json(), "{id} snapshot");
        let full: serde_json::Value = serde_json::from_str(&original).unwrap();
        for (section, key) in [("rows", "timestampUtc"), ("segments", "segments")] {
            let len = full["trace"][key].as_array().unwrap().len();
            for start in (0..=len).step_by(200).map(|v| v as f64).chain([
                len as f64,
                -0.,
                9_007_199_254_740_991.,
            ]) {
                assert_eq!(
                    new.window_json(section, start),
                    old.window_json(section, start),
                    "{id} {section} {start}"
                );
            }
            for start in [
                -1.,
                0.5,
                f64::NAN,
                f64::INFINITY,
                f64::NEG_INFINITY,
                9_007_199_254_740_992.,
            ] {
                assert_eq!(
                    new.window_json(section, start),
                    old.window_json(section, start)
                );
            }
        }
        assert_eq!(new.window_json("other", 0.), old.window_json("other", 0.));
        assert_eq!(new.export_json(), original);
        successes += 1;
    }
    assert!(
        successes >= 200,
        "success corpus unexpectedly reduced: {successes}"
    );
}
#[test]
fn presentation_numbers_keep_float_kind_negative_zero_nulls_and_key_order() {
    use super::output::{Mean, Output, Result, Segment, State, Summary, Trace};
    use serde_json::json;
    let state = State {
        reason: None,
        state: Some(0),
    };
    let value = Output {
        equipment_id: "Unicode λ 🦀".into(),
        policy_id: "p",
        rule_id: "r".into(),
        transport_id: "t",
        result: Result {
            confirmed: vec![None],
            policy_id: "p",
            raw: vec![None],
            unsuppressed_confirmed: vec![None],
            summary: Summary {
                active_seconds: -0.,
                covered_seconds: -0.,
                fault_seconds: -0.,
                reason: None,
                status: "unknown",
            },
        },
        trace: Trace {
            held_seconds: vec![-0.],
            operator_suppression: vec![None],
            processed_means: [(
                "S".into(),
                vec![Mean {
                    ready: true,
                    reason: None,
                    value: Some(-0.),
                }],
            )]
            .into(),
            raw_reason: vec![None],
            state: vec![state.clone()],
            timestamp_utc: vec!["original".into()],
            transition_count: vec![Some(0.)],
            segments: vec![Segment {
                active_seconds: -0.,
                covered_seconds: -0.,
                fault_seconds: -0.,
                end_offset_seconds: -0.,
                start_offset_seconds: -0.,
                confirmed: None,
                event: "observation",
                operator_suppression: None,
                raw: None,
                reason: None,
                source_row: 0,
                state,
                unsuppressed_confirmed: None,
            }],
        },
    };
    // Presentation-only explicit primitive fixture; no scientific expected values.
    let old_value = json!({"equipmentId":"Unicode λ 🦀","policyId":"p","ruleId":"r","transportId":"t",
        "result":{"confirmed":[null],"policyId":"p","raw":[null],"unsuppressedConfirmed":[null],
            "summary":{"activeSeconds":-0.0,"coveredSeconds":-0.0,"faultSeconds":-0.0,"reason":null,"status":"unknown"}},
        "trace":{"heldSeconds":[-0.0],"operatorSuppression":[null],"processedMeans":{"S":[{"ready":true,"reason":null,"value":-0.0}]},
            "rawReason":[null],"state":[{"reason":null,"state":0}],"timestampUtc":["original"],"transitionCount":[0.0],
            "segments":[{"activeSeconds":-0.0,"coveredSeconds":-0.0,"faultSeconds":-0.0,"endOffsetSeconds":-0.0,"startOffsetSeconds":-0.0,
                "confirmed":null,"event":"observation","operatorSuppression":null,"raw":null,"reason":null,"sourceRow":0,
                "state":{"reason":null,"state":0},"unsuppressedConfirmed":null}]}});
    let old = owner_reference::SzvavResultOwner { value: old_value };
    let new = owner::SzvavResultOwner::from_test_output(value);
    assert_eq!(new.export_json(), old.export_json());
    assert_eq!(new.snapshot_json(), old.snapshot_json());
    for section in ["rows", "segments"] {
        assert_eq!(new.window_json(section, -0.), old.window_json(section, -0.));
    }
    let raw = new.export_json();
    assert!(raw.contains("\"transitionCount\":[0.0]"));
    assert!(raw.contains("\"state\":0"));
    assert!(raw.contains("\"sourceRow\":0"));
    assert!(raw.contains("\"value\":-0.0"));
}
