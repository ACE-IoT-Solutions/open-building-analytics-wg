use super::{check_schema, selected_kind_branch};
use serde_json::{json, Value};

fn schema() -> Value {
    json!({
        "$defs": {
            "status": {"properties": {"kind": {"const": "status-any"}, "unit": {"const": "1"}}},
            "mean": {"properties": {"kind": {"const": "mean-speed"}, "unit": {"const": "%"}}}
        },
        "oneOf": [{"$ref": "#/$defs/status"}, {"$ref": "#/$defs/mean"}]
    })
}

#[test]
fn selected_reference_checks_its_unit_and_outer_siblings() {
    let mut schema = schema();
    schema["required"] = json!(["outer"]);
    schema["properties"] = json!({"kind": {}, "unit": {}});
    schema["additionalProperties"] = json!(false);
    let mut issues = vec![];
    check_schema(
        &json!({"kind": "mean-speed", "unit": "1", "extra": true}),
        &schema,
        &schema,
        "",
        &mut issues,
    );
    assert_eq!(issues, ["/unit", "/outer", "/extra"]);
}

#[test]
fn unknown_missing_and_nonstring_selectors_keep_fallback() {
    let schema = schema();
    let branches = schema["oneOf"].as_array().unwrap();
    for value in [json!({}), json!({"kind": 1}), json!({"kind": "unknown"})] {
        assert!(selected_kind_branch(&value, branches, &schema).is_none());
    }
    let mut issues = vec![];
    check_schema(
        &json!({"kind": "unknown", "unit": "1"}),
        &schema,
        &schema,
        "",
        &mut issues,
    );
    assert_eq!(issues, ["/kind"]);
}

#[test]
fn every_branch_must_have_a_distinct_string_constant() {
    let value = json!({"kind": "status-any"});
    for second in [json!({}), json!("status-any"), json!(1)] {
        let mut schema = schema();
        schema["$defs"]["mean"]["properties"]["kind"] = if second.is_object() {
            second
        } else {
            json!({"const": second})
        };
        assert!(
            selected_kind_branch(&value, schema["oneOf"].as_array().unwrap(), &schema).is_none()
        );
    }
}

#[test]
fn unresolved_nonlocal_and_cyclic_references_keep_fallback() {
    for reference in [
        "#/$defs/missing",
        "https://example.invalid/schema",
        "#/$defs/cycle",
    ] {
        let mut schema = schema();
        schema["oneOf"][1] = json!({"$ref": reference});
        schema["$defs"]["cycle"] = json!({"$ref": "#/$defs/cycle"});
        assert!(selected_kind_branch(
            &json!({"kind": "status-any"}),
            schema["oneOf"].as_array().unwrap(),
            &schema,
        )
        .is_none());
    }
}
