use super::*;
use serde_json::json;
#[test]
fn fixed_id_and_public_availability_precede_json_decode() {
    let error = evaluate_request("unrecognized", "NaN").unwrap_err();
    assert_eq!(
        (error.code, error.path.as_str()),
        ("unknown_rule", "/ruleId")
    );
    for id in [
        "vpacc.airflow",
        "vpacc.zone-temperature",
        "vpacc.reheat-differential",
    ] {
        let available = crate::require_native(id).is_ok();
        let error = evaluate_request(id, "NaN").unwrap_err();
        assert_eq!(
            error.code,
            if available {
                "invalid_configuration"
            } else {
                "not_implemented"
            }
        );
        assert_eq!(error.path, if available { "" } else { "/ruleId" });
        let error = evaluate(
            id,
            &Value::Null,
            Some(&json!({"coverageFloor":2})),
            &Value::Null,
        )
        .unwrap_err();
        assert_eq!(
            error.code,
            if available {
                "invalid_parameter"
            } else {
                "not_implemented"
            }
        );
        let input = crate::Inputs {
            timestamps: vec![],
            columns: Default::default(),
        };
        let error = crate::evaluate(id, &input, &crate::Params::new()).unwrap_err();
        assert!(error.starts_with(if available {
            "batch_only:"
        } else {
            "not_implemented:"
        }));
        let error = crate::RuleState::new(id, &crate::Params::new())
            .err()
            .unwrap();
        assert!(error.starts_with(if available {
            "batch_only:"
        } else {
            "not_implemented:"
        }));
    }
}
