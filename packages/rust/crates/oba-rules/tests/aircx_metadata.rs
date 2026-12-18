//! Completed-window native APIs remain separate from canonical alarm/streaming APIs.
use oba_rules::{evaluate, metadata, require_native, Inputs, Params, RuleState};
use std::collections::BTreeMap;

#[test]
fn all_seventeen_native_c6_definitions_refuse_canonical_and_streaming_projection() {
    let cards: Vec<_> = metadata()
        .into_iter()
        .filter(|card| card["pipeline"].get("aircx").is_some())
        .collect();
    assert_eq!(cards.len(), 17);
    for card in cards {
        let id = card["id"].as_str().unwrap();
        assert_eq!(card["status"], "draft");
        assert_eq!(card["specVersion"], "0.4.0");
        for (language, entry) in card["implementations"].as_object().unwrap() {
            if ["python", "rust", "r", "sql"].contains(&language.as_str()) {
                assert_eq!(entry["status"], "implemented");
                assert!(entry["path"].is_string());
                if language == "r" {
                    assert_eq!(entry["path"], "packages/r/R/aircx-api.R");
                }
                if language == "sql" {
                    assert_eq!(
                        entry["path"],
                        format!(
                            "packages/sql/aircx/rules/{}.sql",
                            id.strip_prefix("aircx.").unwrap()
                        )
                    );
                }
            } else {
                assert_eq!(entry["status"], "not_implemented");
                assert!(entry["path"].is_null());
            }
        }
        require_native(id).unwrap();
        let expected = "batch_only: use aircx::evaluate_condition with explicit aircx_binding and completed-window output";
        let input = Inputs {
            timestamps: vec![f64::NAN],
            columns: BTreeMap::new(),
        };
        assert_eq!(evaluate(id, &input, &Params::new()).unwrap_err(), expected);
        assert!(RuleState::new(id, &Params::new())
            .err()
            .unwrap()
            .contains(expected));
    }
}
