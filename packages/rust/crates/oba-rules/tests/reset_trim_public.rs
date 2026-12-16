//! Actual admitted capability and generic-route ownership before poisoned caller data.
use oba_rules::{reset_trim, Inputs, Params};
#[test]
fn admitted_family_owns_every_public_transport_before_input() {
    for id in ["openfdd.reset-1", "openfdd.trim-1"] {
        let card = oba_rules::describe(id).unwrap();
        assert_eq!(
            card["pipeline"]["resetTrim"]["profileId"],
            reset_trim::PROFILE_ID
        );
        oba_rules::require_native(id).unwrap();
        // Admitted malformed requests reach this family's shape admission.
        for text in ["", "NaN", "{}", "{\"parameters\":false}"] {
            let failure = reset_trim::evaluate_request(id, text).unwrap_err();
            assert_eq!(failure.code, "shape");
            assert_eq!(failure.path, "");
            assert_eq!(failure.sqlstate, None);
        }
        let input = Inputs {
            timestamps: vec![f64::NAN],
            columns: Default::default(),
        };
        let params = Params::from([("invalid".into(), f64::NAN)]);
        let expected = reset_trim::reject_generic(id).unwrap_err();
        assert!(expected.starts_with("batch_only:"));
        assert_eq!(
            oba_rules::evaluate(id, &input, &params).unwrap_err(),
            expected
        );
        assert_eq!(
            oba_rules::RuleState::new(id, &params).err().unwrap(),
            expected
        );
        assert_eq!(
            oba_rules::core::State::new(id, &params).err().unwrap(),
            expected
        );
        assert_eq!(
            oba_rules::source_profile::evaluate_f64(id, &input, &params).unwrap_err(),
            expected
        );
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
        assert_eq!(error.code, "batch_only");
        assert_eq!(error.path, "/ruleId");
        assert_eq!(error.message, expected);
    }
}
