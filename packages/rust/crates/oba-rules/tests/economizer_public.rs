//! Earliest ordinary availability precedes all economizer JSON argument validation.
use oba_rules::economizer_screening;
use serde_json::json;
#[test]
fn unavailable_economizer_precedes_malformed_json_values() {
    for id in ["unknown.rule", "g36.fcu.fc01"] {
        let available = oba_rules::require_native(id);
        assert!(
            available.is_err(),
            "unadmitted rule must remain unavailable"
        );
        let expected = if available.unwrap_err().starts_with("Unknown rule") {
            "unknown_rule"
        } else {
            "not_implemented"
        };
        for root in [json!(null), json!(false), json!(0), json!(""), json!([])] {
            let error = economizer_screening::evaluate(id, &root, Some(&root), &root, Some(&root))
                .unwrap_err();
            assert_eq!(error.code, expected);
            assert_eq!(error.path, "/ruleId");
            assert_eq!(
                economizer_screening::preflight_request(id, &root)
                    .unwrap_err()
                    .code,
                expected
            );
            assert_eq!(
                economizer_screening::preflight(id, Some(&root), &root, Some(&root))
                    .unwrap_err()
                    .code,
                expected
            );
            assert_eq!(
                economizer_screening::evaluate_request(id, &root)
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
            oba_rules::evaluate(id, &input, &Default::default()).unwrap_err(),
            oba_rules::require_native(id).unwrap_err()
        );
        assert_eq!(
            oba_rules::RuleState::new(id, &Default::default())
                .err()
                .unwrap(),
            oba_rules::require_native(id).unwrap_err()
        );
    }
}

#[test]
fn admitted_economizer_still_refuses_generic_alarm_projection() {
    for n in 1..=6 {
        let id = format!("openfdd.econ-{n}");
        oba_rules::require_native(&id).unwrap();
        let input = oba_rules::Inputs {
            timestamps: vec![f64::NAN],
            columns: Default::default(),
        };
        assert!(oba_rules::evaluate(&id, &input, &Default::default()).is_err());
        assert!(oba_rules::RuleState::new(&id, &Default::default()).is_err());
        let error = economizer_screening::preflight(&id, Some(&json!(false)), &json!(null), None)
            .unwrap_err();
        assert_eq!(error.code, "invalid_parameter");
    }
}

#[test]
fn admitted_foreign_vpacc_precedes_economizer_argument_validation() {
    oba_rules::require_native("vpacc.airflow").unwrap();
    let invalid = json!(false);
    let error = economizer_screening::evaluate(
        "vpacc.airflow",
        &invalid,
        Some(&invalid),
        &invalid,
        Some(&invalid),
    )
    .unwrap_err();
    assert_eq!(
        (error.code.as_str(), error.path.as_str()),
        ("unknown_rule", "/ruleId")
    );
}
