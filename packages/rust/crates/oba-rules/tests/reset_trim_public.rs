//! Catalog capability is intentionally absent pending a separately reviewed card admission.
use oba_rules::{reset_trim, Inputs, Params};
#[test]
fn unavailable_family_owns_every_public_transport_before_input() {
    for id in ["openfdd.reset-1", "openfdd.trim-1"] {
        assert!(oba_rules::describe(id).is_err());
        for text in ["", "NaN", "{}", "{\"parameters\":false}"] {
            let failure = reset_trim::evaluate_request(id, text).unwrap_err();
            assert_eq!(failure.code, "not_implemented");
            assert_eq!(failure.path, "/ruleId");
            assert_eq!(failure.sqlstate, None);
        }
        let input = Inputs {
            timestamps: vec![f64::NAN],
            columns: Default::default(),
        };
        let params = Params::from([("invalid".into(), f64::NAN)]);
        // Owned absent IDs must reach their own availability guard before another
        // family's catalog lookup, despite poisoned input and parameter values.
        let expected = reset_trim::evaluate_request(id, "invalid")
            .unwrap_err()
            .to_string();
        assert_eq!(
            oba_rules::evaluate(id, &input, &params).unwrap_err(),
            expected
        );
        assert_eq!(
            oba_rules::RuleState::new(id, &params).err().unwrap(),
            expected
        );
        assert!(oba_rules::core::State::new(id, &params)
            .err()
            .unwrap()
            .starts_with("not_implemented"));
        assert!(oba_rules::source_profile::evaluate_f64(id, &input, &params)
            .unwrap_err()
            .starts_with("not_implemented"));
        let source = oba_rules::source_profile::SourceInput {
            timestamps: vec![],
            columns: Default::default(),
        };
        let error = oba_rules::source_profile::evaluate_source_input(
            id,
            &source,
            Some(&serde_json::json!(false)),
        )
        .unwrap_err();
        assert_eq!(error.code, "not_implemented");
    }
}
