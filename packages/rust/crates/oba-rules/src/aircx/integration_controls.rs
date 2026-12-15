use super::*;
use serde_json::json;

#[test]
fn known_unavailable_and_unknown_precede_malformed_requests() {
    let definitions: Value = serde_json::from_str(include_str!("data/conditions.json")).unwrap();
    for id in definitions.as_object().unwrap().keys() {
        if crate::require_native(id).is_err() {
            assert_eq!(preflight(id).unwrap_err().code, "not_implemented");
            let actual: Value = serde_json::from_str(&evaluate_json(id, "not-json")).unwrap();
            assert_eq!(actual["error"]["code"], "not_implemented");
        }
    }
    assert_eq!(preflight("unknown").unwrap_err().code, "unknown_rule");
}

#[test]
fn exact_pipeline_identity_has_one_administrative_refusal() {
    let id = "aircx.air.low-sat";
    let group = json!("airside");
    let valid = json!({"aircx": {
        "policyId":"oba-aircx-pnnl27338-corrected-v1",
        "conditionId":id,"groupId":group
    }});
    assert!(check_pipeline(id, &group, &valid).is_ok());
    let mut extra_outer = valid.clone();
    extra_outer["foreign"] = json!(true);
    let mut extra_inner = valid.clone();
    extra_inner["aircx"]["foreign"] = json!(true);
    let mut wrong_policy = valid.clone();
    wrong_policy["aircx"]["policyId"] = json!("other");
    let mut wrong_id = valid.clone();
    wrong_id["aircx"]["conditionId"] = json!("aircx.air.high-sat");
    let mut wrong_group = valid.clone();
    wrong_group["aircx"]["groupId"] = json!("hot-water");
    for pipeline in [
        extra_outer,
        extra_inner,
        wrong_policy,
        wrong_id,
        wrong_group,
        json!({"aircx": null}),
        json!([]),
    ] {
        assert_eq!(
            check_pipeline(id, &group, &pipeline).unwrap_err(),
            AircxError::new("invalid_configuration", "/card/pipeline")
        );
    }
}

#[test]
fn typed_completed_output_retains_only_ten_fields_and_native_priority() {
    let id = "aircx.air.low-sat";
    let binding = native::controls::binding(id, "airside");
    let frame = native::controls::empty_frame(&binding);
    let output = evaluate_admitted(id, &frame, None, &binding).unwrap();
    let serialized = serde_json::to_value(output).unwrap();
    assert_eq!(serialized.as_object().unwrap().len(), 10);
    for key in ["raw", "confirmed", "timeline", "summary", "sourceSummary"] {
        assert!(serialized.get(key).is_none());
    }
    assert_eq!(serialized["inputCount"], 0);
    assert_eq!(
        evaluate_admitted(id, &Value::Null, Some(&json!({"bad": 1})), &Value::Null)
            .unwrap_err()
            .path,
        "/binding"
    );
    assert_eq!(
        evaluate_admitted(id, &Value::Null, Some(&json!({"bad": 1})), &binding)
            .unwrap_err()
            .path,
        "/parameters/bad"
    );
}

#[test]
fn configuration_only_uses_the_same_native_admission_priority() {
    let definitions: Value = serde_json::from_str(include_str!("data/conditions.json")).unwrap();
    for (id, definition) in definitions.as_object().unwrap() {
        let binding = native::controls::binding(id, definition["groupId"].as_str().unwrap());
        assert!(native::boundary::configure(id, &binding, None).is_ok());
        let bad_params = json!({"peerUnknownParameter": 1});
        assert_eq!(
            native::boundary::configure(id, &binding, Some(&bad_params))
                .err()
                .unwrap(),
            (
                "invalid_configuration",
                "/parameters/peerUnknownParameter".into()
            )
        );
        let mut bad_binding = binding.clone();
        bad_binding["profileId"] = json!("unsupported-peer-profile");
        assert_eq!(
            native::boundary::configure(id, &bad_binding, Some(&bad_params))
                .err()
                .unwrap(),
            ("unsupported_profile", "/binding/profileId".into())
        );
        if crate::require_native(id).is_err() {
            let reply: Value =
                serde_json::from_str(&validate_configuration_json(id, "bad-json")).unwrap();
            assert_eq!(reply["error"]["code"], "not_implemented");
        }
    }
    let reply: Value =
        serde_json::from_str(&validate_configuration_json("unknown", "bad-json")).unwrap();
    assert_eq!(reply["error"]["code"], "unknown_rule");
}
