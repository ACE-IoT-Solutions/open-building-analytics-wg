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

#[test]
fn raw_json_objects_reach_their_original_numeric_kind_checks() {
    let id = "aircx.air.high-duct-pressure";
    let binding = native::controls::binding(id, "airside");
    let frame = native::controls::empty_frame(&binding);
    let marker = json!({"$serde_json::private::Number":"900"});
    let request = json!({"aircx_binding":binding,"parameters":{"analysisWindowSeconds":marker},"frame":frame});
    let raw = request.to_string();
    for raw in [raw.clone(), raw.replace("::Number", "::Numb\\u0065r")] {
        let result: Value = serde_json::from_str(&evaluate_json(id, &raw)).unwrap();
        assert_eq!(result["error"]["code"], "invalid_configuration");
        assert_eq!(result["error"]["path"], "/parameters/analysisWindowSeconds");
    }
    let configuration = json!({"aircx_binding":binding,"parameters":request["parameters"]});
    let result: Value =
        serde_json::from_str(&validate_configuration_json(id, &configuration.to_string())).unwrap();
    assert_eq!(result["error"]["path"], "/parameters/analysisWindowSeconds");

    let mut binding = binding;
    binding["intendedSamplePeriodSeconds"] = json!({"$serde_json::private::Number":"60"});
    let configuration = json!({"aircx_binding":binding});
    let result: Value =
        serde_json::from_str(&validate_configuration_json(id, &configuration.to_string())).unwrap();
    assert_eq!(result["error"]["code"], "invalid_configuration");
    assert_eq!(
        result["error"]["path"],
        "/binding/intendedSamplePeriodSeconds"
    );
}

#[test]
fn raw_row_measurement_objects_never_become_scalars() {
    let id = "aircx.air.high-duct-pressure";
    let binding = native::controls::binding(id, "airside");
    let mut frame = native::controls::empty_frame(&binding);
    frame["rows"] = json!([{"timestampUtc":"2026-01-05T00:00:00Z","values":{
        "identity":"plant","status":1,"supplyTemperature":20,
        "ductPressure":{"$serde_json::private::Number":"250"},"zoneDampers":20,"zoneReheat":0
    }}]);
    let request = json!({"aircx_binding":binding,"frame":frame});
    let result: Value = serde_json::from_str(&evaluate_json(id, &request.to_string())).unwrap();
    assert_eq!(result["error"]["code"], "invalid_shape");
    assert_eq!(result["error"]["path"], "/input/rows/0/values");
}
