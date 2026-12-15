//! Earliest ordinary availability precedes all economizer JSON argument validation.
use oba_rules::economizer_screening;
use serde_json::json;
#[test]
fn unavailable_economizer_precedes_malformed_json_values() {
    for n in 1..=6 {
        let id = format!("openfdd.econ-{n}");
        let available = oba_rules::require_native(&id);
        assert!(available.is_err(), "metadata stage must remain unavailable");
        let expected = if available.unwrap_err().starts_with("Unknown rule") {
            "unknown_rule"
        } else {
            "not_implemented"
        };
        for root in [json!(null), json!(false), json!(0), json!(""), json!([])] {
            let error = economizer_screening::evaluate(&id, &root, Some(&root), &root, Some(&root))
                .unwrap_err();
            assert_eq!(error.code, expected);
            assert_eq!(error.path, "/ruleId");
            assert_eq!(
                economizer_screening::preflight_request(&id, &root)
                    .unwrap_err()
                    .code,
                expected
            );
            assert_eq!(
                economizer_screening::preflight(&id, Some(&root), &root, Some(&root))
                    .unwrap_err()
                    .code,
                expected
            );
            assert_eq!(
                economizer_screening::evaluate_request(&id, &root)
                    .unwrap_err()
                    .code,
                expected
            );
        }
        let input = oba_rules::Inputs {
            timestamps: vec![f64::NAN],
            columns: Default::default(),
        };
        assert_eq!(
            oba_rules::evaluate(&id, &input, &Default::default()).unwrap_err(),
            oba_rules::require_native(&id).unwrap_err()
        );
        assert_eq!(
            oba_rules::RuleState::new(&id, &Default::default())
                .err()
                .unwrap(),
            oba_rules::require_native(&id).unwrap_err()
        );
    }
}
