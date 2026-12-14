//! Definitions without kernels remain describable and fail before observation processing.
use oba_rules::{describe, evaluate, metadata, require_native, Inputs, Params, RuleState};
use std::collections::BTreeMap;

#[test]
fn catalog_separates_definitions_from_native_capabilities() {
    let cards = metadata();
    assert_eq!(cards.len(), 31);
    let native: Vec<_> = cards
        .iter()
        .filter(|card| card["implementations"]["rust"]["status"] != "not_implemented")
        .collect();
    assert_eq!(native.len(), 31);
    for number in 1..=15 {
        let id = format!("openfdd.fc{number}");
        let card = describe(&id).unwrap();
        assert!(card["pipeline"]["profile"]["sourceRuleId"]
            .as_str()
            .unwrap()
            .starts_with(&format!("FC{number}")));
        assert!(require_native(&id).is_ok());
        assert!(RuleState::new(&id, &Params::new())
            .err()
            .unwrap()
            .contains("batch_only"));
        let malformed = Inputs {
            timestamps: vec![f64::NAN],
            columns: BTreeMap::new(),
        };
        assert!(evaluate(&id, &malformed, &Params::new())
            .unwrap_err()
            .contains("Required Source column missing"));
    }
    assert!(describe("unknown.rule")
        .unwrap_err()
        .contains("Unknown rule"));
}
