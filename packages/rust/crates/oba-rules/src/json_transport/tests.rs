use super::*;
use serde_json::json;

#[test]
fn ordinary_objects_never_become_private_numbers() {
    for text in [
        r#"{"$serde_json::private::Number":"0.5"}"#,
        r#"{"$serde_json::private::Numb\u0065r":"0.5"}"#,
        r#"{"$serde_json::private::Number":null}"#,
        r#"{"$serde_json::private::Number":"1e999","a":0}"#,
        r#"{"a":0,"$serde_json::private::Number":"1e999"}"#,
    ] {
        let value = from_str(text).unwrap();
        assert!(value.is_object(), "{text}");
        assert_eq!(from_slice(text.as_bytes()).unwrap(), value);
    }
    let value = from_str(
        r#"[{"$serde_json::private::Number":"5"},{"x":{"$serde_json::private::Number":"0"}}]"#,
    )
    .unwrap();
    assert!(value[0].is_object());
    assert!(value[1]["x"].is_object());
}

#[test]
fn scalar_lexemes_match_existing_number_semantics() {
    for text in [
        "0",
        "-0",
        "-0.0",
        "0.5",
        "1e999",
        "-1e-999",
        "5e-324",
        "9007199254740993",
        "18446744073709551616",
        "1.000000000000000000000000000000000000000000001",
        "1.7976931348623157e308",
        "1.7976931348623159e308",
        "null",
        "true",
        "false",
        r#""line\n\u0061""#,
    ] {
        let old: Value = serde_json::from_str(text).unwrap();
        let value = from_str(text).unwrap();
        assert_eq!(value, old, "{text}");
        assert_eq!(value.to_string(), old.to_string(), "{text}");
        if let Some(number) = value.as_f64() {
            assert_eq!(number.to_bits(), old.as_f64().unwrap().to_bits(), "{text}");
        }
    }
}

#[test]
fn duplicate_keys_and_containers_keep_last_values_and_lexical_keys() {
    let value = from_str(r#"{"z":0,"params":{"old":0},"a\n":2,"params":{"$serde_json::private::Number":"5"},"a":1,"z":[{"x":1,"x":2}]}"#).unwrap();
    assert_eq!(value["params"], json!({"$serde_json::private::Number":"5"}));
    assert_eq!(value["z"][0]["x"], 2);
    assert_eq!(
        value
            .as_object()
            .unwrap()
            .keys()
            .map(String::as_str)
            .collect::<Vec<_>>(),
        ["a", "a\n", "params", "z"]
    );
}

#[test]
fn results_own_all_keys_and_values_after_input_is_dropped() {
    let value = {
        let text = String::from(
            r#"{"new\nkey":["escaped\ttext",{"$serde_json::private::Number":"5"},1e999]}"#,
        );
        from_str(&text).unwrap()
    };
    assert_eq!(value["new\nkey"][0], "escaped\ttext");
    assert!(value["new\nkey"][1].is_object());
    assert_eq!(value["new\nkey"][2].to_string(), "1e999");
}

#[test]
fn malformed_json_and_recursion_budget_match_ordinary_value_admission() {
    for text in [
        "",
        " ",
        "{",
        "[1,]",
        "{\"a\":}",
        "true false",
        "01",
        "NaN",
        "Infinity",
    ] {
        assert!(from_str(text).is_err(), "{text}");
    }
    assert!(from_slice(&[b'"', 255, b'"']).is_err());
    for depth in [1, 126, 127, 128, 129] {
        for object in [false, true] {
            let (open, close) = if object { ("{\"k\":", "}") } else { ("[", "]") };
            let text = format!("{}0{}", open.repeat(depth), close.repeat(depth));
            assert_eq!(
                from_str(&text).is_ok(),
                serde_json::from_str::<Value>(&text).is_ok(),
                "depth {depth} object {object}"
            );
        }
    }
}

#[test]
fn vpacc_raw_params_are_validated_before_missing_binding() {
    for text in [
        r#"{"params":{"coverageFloor":{"$serde_json::private::Number":"0"}}}"#,
        r#"{"params":{"coverageFloor":{"$serde_json::private::Numb\u0065r":"0.5"}}}"#,
        r#"{"params":{"coverageFloor":1},"params":{"coverageFloor":{"$serde_json::private::Number":"0.5"}}}"#,
    ] {
        let error = crate::vpacc::evaluate_request("vpacc.airflow", text).unwrap_err();
        assert_eq!(error.code, "invalid_parameter");
        assert_eq!(error.path, "/params/coverageFloor");
    }
}

#[test]
fn economizer_decoded_object_reaches_its_parameter_phase() {
    let request =
        from_str(r#"{"params":{"econ1_damper_max":{"$serde_json::private::Number":"5"}}}"#)
            .unwrap();
    let error =
        crate::economizer_screening::evaluate_request("openfdd.econ-1", &request).unwrap_err();
    assert_eq!(error.code, "invalid_parameter");
    assert_eq!(error.path, "/params/econ1_damper_max");
}
