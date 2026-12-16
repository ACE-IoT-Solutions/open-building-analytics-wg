use super::*;
use serde_json::Value;
#[test]
fn complete_owner_matches_raw_and_all_original_windows() {
    let mut input = super::super::RetainedInput::default();
    for raw in include_str!("fixtures/requests.jsonl").lines() {
        let request: Value = serde_json::from_str(raw).unwrap();
        let id = if request["rule_id"] == "RESET-1" {
            "openfdd.reset-1"
        } else {
            "openfdd.trim-1"
        };
        let old = super::super::evaluate_serializable_request(id, raw);
        let new = input.evaluate_complete(id, raw);
        match (old, new) {
            (Ok(old), Ok(new)) => {
                let raw = serde_json::to_string(&old).unwrap();
                assert_eq!(new.full_json().unwrap(), raw);
                let full: Value = serde_json::from_str(&raw).unwrap();
                for (name, section) in [
                    ("timeline", OutputSection::Timeline),
                    ("source_summary", OutputSection::SourceSummary),
                ] {
                    let rows = full[name].as_array().unwrap();
                    let mut collected = Vec::new();
                    for start in (0..rows.len()).step_by(3) {
                        let page: Vec<Value> = serde_json::from_str(
                            &new.window_json(section, start as u64, 3).unwrap(),
                        )
                        .unwrap();
                        collected.extend(page);
                    }
                    assert_eq!(&collected, rows);
                    assert_eq!(
                        new.window_json(section, 9_007_199_254_740_991, 200)
                            .unwrap(),
                        "[]"
                    );
                    for count in [0, 201, usize::MAX] {
                        assert_eq!(
                            new.window_json(section, 0, count).unwrap_err().code,
                            "invalid_window"
                        );
                    }
                }
                assert_eq!(
                    new.initial_view_json(u64::MAX).unwrap_err().code,
                    "invalid_window"
                );
            }
            (Err(old), Err(new)) => assert_eq!(old, new),
            _ => panic!("Fresh complete owner changed native success/refusal"),
        }
    }
}
