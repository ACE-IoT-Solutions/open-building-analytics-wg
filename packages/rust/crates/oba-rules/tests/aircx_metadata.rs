//! Completed-window definitions remain metadata only, before all input admission.
use oba_rules::{evaluate, metadata, require_native, Inputs, Params, RuleState};
use std::collections::BTreeMap;

#[test]
fn all_seventeen_c6_definitions_refuse_before_bad_inputs_and_parameters() {
    let cards: Vec<_> = metadata()
        .into_iter()
        .filter(|card| card["pipeline"].get("aircx").is_some())
        .collect();
    assert_eq!(cards.len(), 17);
    for card in cards {
        let id = card["id"].as_str().unwrap();
        assert_eq!(card["status"], "draft");
        assert_eq!(card["specVersion"], "0.4.0");
        for entry in card["implementations"].as_object().unwrap().values() {
            assert_eq!(entry["status"], "not_implemented");
            assert!(entry["path"].is_null());
        }
        let expected = format!("not_implemented: no native Rust kernel for {id}");
        assert!(require_native(id).unwrap_err().contains(&expected));
        let input = Inputs {
            timestamps: vec![f64::NAN],
            columns: BTreeMap::new(),
        };
        assert_eq!(
            evaluate(id, &input, &Params::new()).unwrap_err(),
            "not_implemented at /conditionId"
        );
        assert!(RuleState::new(id, &Params::new())
            .err()
            .unwrap()
            .contains(&expected));
    }
}
