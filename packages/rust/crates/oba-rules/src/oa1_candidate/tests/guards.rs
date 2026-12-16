use super::*;
#[test]
fn availability_identity_before_payload() {
    let disabled = Admission {
        enabled: false,
        ..admission()
    };
    let wrong = Admission {
        profile: "fixed-six",
        ..admission()
    };
    for gate in [None, Some(&disabled), Some(&wrong)] {
        assert_eq!(
            run(RULE, &[0xff], gate).err().unwrap().code,
            "candidate_unavailable"
        );
    }
    assert_eq!(
        run("OA-1", &[0xff], Some(&admission())).err().unwrap().code,
        "rule_identity"
    );
    assert_eq!(
        run(RULE, &[0xff], Some(&admission())).err().unwrap().code,
        "strict_json"
    );
}
#[test]
fn strict_kinds_duplicates_surrogates_and_negative_zero() {
    for text in [
        r#"{"x":1,"x":2}"#,
        r#"{"x":1,"\u0078":2}"#,
        r#"{"x":[{"a":1,"a":2}]}"#,
        r#"{"x":"\ud800"}"#,
        r#"{"x":NaN}"#,
        r#"{"x":Infinity}"#,
    ] {
        assert_eq!(
            run(RULE, text.as_bytes(), Some(&admission()))
                .err()
                .unwrap()
                .code,
            "strict_json"
        );
    }
    let parsed =
        json::parse(br#"{"a":-0,"b":-1e-400,"c":{"$serde_json::private::Number":"1"}}"#).unwrap();
    assert_eq!(
        parsed.get("a").unwrap().number().unwrap().to_bits(),
        (-0.0_f64).to_bits()
    );
    assert_eq!(
        parsed.get("b").unwrap().number().unwrap().to_bits(),
        (-0.0_f64).to_bits()
    );
    assert!(matches!(parsed.get("c"), Some(json::Node::Object(_))));
    for value in [
        serde_json::json!(true),
        serde_json::json!("20"),
        serde_json::json!([]),
        serde_json::json!({}),
        serde_json::json!({"$serde_json::private::Number":"1"}),
        serde_json::json!({"$serde_json::private::Number":1}),
        serde_json::json!({"value":1}),
    ] {
        let mut request = healthy();
        request["columns"]["mixed_air_temperature"][0] = value;
        assert_eq!(evaluate(&request).err().unwrap().code, "numeric_cell");
    }
    let bytes = serde_json::to_string(&healthy()).unwrap().replacen(
        "\"mixed_air_temperature\":[16",
        "\"mixed_air_temperature\":[1e400",
        1,
    );
    assert_eq!(
        run(RULE, bytes.as_bytes(), Some(&admission()))
            .err()
            .unwrap()
            .code,
        "numeric_cell"
    );
}
#[test]
fn exact_clock_domain_and_priority() {
    for clock in [
        "2020-01-01T00:00:00",
        "2020-02-30T00:00:00Z",
        "2020-01-01T00:00:60Z",
        "2020-01-01T00:00:00.0000001Z",
        "2020-01-01T00:00:00+14:01",
    ] {
        let mut request = healthy();
        request["timestampUtc"][0] = Value::String(clock.into());
        assert_eq!(evaluate(&request).err().unwrap().code, "clock");
    }
    let mut request = healthy();
    request["timestampUtc"][1] = Value::String("2019-12-31T19:00:00-05:00".into());
    let error = evaluate(&request).err().unwrap();
    assert_eq!(
        (error.code, error.path.as_str()),
        ("clock_order", "/timestampUtc/1")
    );
    request["columns"]["mixed_air_temperature"]
        .as_array_mut()
        .unwrap()
        .pop();
    request["parameterization"]["overrides"] = serde_json::json!({"require_run_proof":null});
    assert_eq!(evaluate(&request).err().unwrap().code, "clock_order");
    request["binding"]["roles"]["mixed_air_temperature"]["sourceUnit"] =
        Value::String("DEG_F".into());
    assert_eq!(evaluate(&request).err().unwrap().code, "binding");
}
#[test]
fn explicit_unbound_columns_and_canonical_defaults() {
    let mut request = healthy();
    let expected = evaluate(&request).unwrap().envelope;
    request["columns"]
        .as_object_mut()
        .unwrap()
        .remove("supply_fan_command");
    assert_eq!(evaluate(&request).err().unwrap().code, "columns");
    request["binding"]["roles"]["supply_fan_command"]["column"] = Value::Null;
    assert_eq!(evaluate(&request).unwrap().envelope, expected);
    request["parameterization"] = serde_json::json!({"adapter":"canonical-v1","values":{}});
    assert_eq!(evaluate(&request).unwrap().envelope, expected);
}
#[test]
fn mixed_containers_and_root_shape_resource_priority() {
    let expected = read(draft().join("_generated/initial-seven/healthy/expected.json"));
    for depth in [95, 96, 97] {
        let mut value = Value::from(0);
        for index in 0..depth - 3 {
            value = if index % 2 == 0 {
                Value::Array(vec![value])
            } else {
                serde_json::json!({"next":value})
            };
        }
        let mut request = healthy();
        request["parameterization"]["overrides"] =
            serde_json::json!({"require_operational_gate":value,"require_run_proof":1});
        if depth <= 96 {
            assert_eq!(evaluate(&request).unwrap().envelope, expected);
        } else {
            assert_eq!(evaluate(&request).err().unwrap().code, "strict_json");
        }
    }
    for (depth, code) in [(96, "request_shape"), (97, "strict_json")] {
        let raw = format!("{}0{}", "[".repeat(depth), "]".repeat(depth));
        assert_eq!(
            run(RULE, raw.as_bytes(), Some(&admission()))
                .err()
                .unwrap()
                .code,
            code
        );
    }
}
#[test]
fn root_identity_and_column_length_before_parameters() {
    let mut request = healthy();
    request["profileId"] = Value::String("fixed-six".into());
    request["timestampUtc"][0] = Value::String("bad".into());
    assert_eq!(evaluate(&request).err().unwrap().code, "rule_identity");
    let mut request = healthy();
    request["columns"]["mixed_air_temperature"]
        .as_array_mut()
        .unwrap()
        .pop();
    request["parameterization"]["overrides"] = serde_json::json!({"require_run_proof":null});
    assert_eq!(evaluate(&request).err().unwrap().code, "column_length");
}
