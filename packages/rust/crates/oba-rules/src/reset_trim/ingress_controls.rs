//! Plain-JSON duplicate/order/ownership controls, independent of projection mechanics.
use super::{ingress, tests::response, PROFILE_ID};
use serde_json::json;

#[test]
fn duplicate_top_containers_replace_their_order_sidecars() {
    let (value, order) = ingress::parse(
        r#"{"parameters":{"old":0},"history":[{"values":{"old":0}}],
        "parameters":{"z":1,"a":2,"z":3},
        "history":[{"values":{"old":0},"values":{"y":1,"x":2,"y":3}},
                   {"values":{"second":0}}]}"#,
    )
    .unwrap();
    assert_eq!(value["parameters"], json!({"z":3,"a":2}));
    assert_eq!(value["history"][0]["values"], json!({"y":3,"x":2}));
    assert_eq!(order.parameters, ["z", "a"]);
    assert_eq!(order.roles, [vec!["y", "x"], vec!["second"]]);
    for text in [
        r#"{"parameters":{"old":0},"parameters":null,
            "history":[{"values":{"old":0}}],"history":{}}"#,
        r#"{"parameters":[],"history":[{"values":{"old":0},"values":false}]}"#,
    ] {
        let (_, order) = ingress::parse(text).unwrap();
        assert!(order.parameters.is_empty());
        assert!(order.roles.iter().all(Vec::is_empty));
    }
}

#[test]
fn escaped_keys_keep_ordinary_object_kinds_and_first_positions() {
    let (value, order) = ingress::parse(
        r#"{"p\u0061rameters":{"z":1,"\u0061":2,"a":3},
        "history":[{"v\u0061lues":{"x":{"$serde_json::private::Numb\u0065r":"1"},
                                     "\u0078":{"nested":[1]},"y":2}}]}"#,
    )
    .unwrap();
    assert_eq!(order.parameters, ["z", "a"]);
    assert_eq!(order.roles, [vec!["x", "y"]]);
    assert_eq!(value["parameters"]["a"], 3);
    assert!(value["history"][0]["values"]["x"].is_object());
    let sentinel = r#"{"$serde_json::private::Numb\u0065r":"1"}"#;
    let request = format!(
        r#"{{"profile_id":"{PROFILE_ID}","rule_id":"RESET-1","poll_seconds":300,
        "parameters":{{"reset_slope":{sentinel}}},"history":[]}}"#
    );
    assert_eq!(
        response(&request),
        json!({"error":{"code":"parameter_number","path":"/parameters/reset_slope"}})
    );
}

#[test]
fn projected_cells_and_sidecars_own_their_data() {
    let mut text = String::from(
        r#"{"parameters":{"z":9007199254740993,"a":-0.0},
        "history":[{"values":{"tiny":5e-324,"label":"\u0061","missing":null}}]}"#,
    );
    let (value, order) = ingress::parse(&text).unwrap();
    text.clear();
    text.push_str("caller replaced every byte");
    assert_eq!(value["parameters"]["z"].to_string(), "9007199254740993");
    assert_eq!(
        value["parameters"]["a"].as_f64().unwrap().to_bits(),
        (-0.0f64).to_bits()
    );
    assert_eq!(
        value["history"][0]["values"]["tiny"]
            .as_f64()
            .unwrap()
            .to_bits(),
        1
    );
    assert_eq!(value["history"][0]["values"]["label"], "a");
    assert!(value["history"][0]["values"]["missing"].is_null());
    assert_eq!(order.parameters, ["z", "a"]);
    assert_eq!(order.roles, [vec!["tiny", "label", "missing"]]);
}

#[test]
fn last_duplicate_values_still_use_the_first_source_error_position() {
    let request = format!(
        r#"{{"profile_id":"{PROFILE_ID}","rule_id":"RESET-1","poll_seconds":300,
        "parameters":{{"confirm_min":false,"reset_slope":false}},
        "parameters":{{"reset_slope":25,"confirm_min":false,"reset_slope":false}},
        "history":[]}}"#
    );
    assert_eq!(
        response(&request),
        json!({"error":{"code":"parameter_number","path":"/parameters/reset_slope"}})
    );
    // Discarded duplicate values still undergo the complete syntax/depth projection.
    let nested = format!("{}0{}", "[".repeat(128), "]".repeat(128));
    assert!(ingress::parse(&format!(r#"{{"history":{nested},"history":[]}}"#)).is_err());
}

#[test]
fn retained_root_dispatch_preserves_full_json_validation() {
    let object = r#"{"parameters":{"z":1,"a":2},"history":[{"values":{"x":1}}]}"#;
    for whitespace in ["", " ", "\t", "\r", "\n", " \t\r\n"] {
        let text = format!("{whitespace}{object}{whitespace}");
        let original = ingress::parse(&text).unwrap();
        let retained = ingress::parse_reusing(&text, None).unwrap();
        assert_eq!(retained.value, original.0);
        assert_eq!(retained.order.parameters, original.1.parameters);
        assert_eq!(retained.order.roles, original.1.roles);
    }
    for text in [
        format!("\u{00a0}{object}"),
        format!("\u{feff}{object}"),
        format!("{object} true"),
        format!("{object}{{}}"),
        format!("{object}\0"),
        "{".into(),
        "[".into(),
    ] {
        assert!(ingress::parse(&text).is_err());
        assert!(ingress::parse_reusing(&text, None).is_err());
    }
    for text in ["null", "[]", "42", "\"x\""] {
        assert_eq!(
            ingress::parse_reusing(text, None).unwrap().value,
            ingress::parse(text).unwrap().0
        );
    }
}
