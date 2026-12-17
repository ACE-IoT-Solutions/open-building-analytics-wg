//! Frozen independent row parser controls; column inference/whole result is later.
use super::{
    row_text,
    scalar::{Cell, Kind},
};
use serde_json::{json, Value};
use sha2::{Digest, Sha256};

#[test]
fn source_frozen_row_tokens_bits_invalidity_and_integer_flag() {
    let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
        .join("_generated/test-fixtures/docs/evidence/cw3-primary-native-private-20261217/_generated/numeric-dtype-controls.json");
    let body = std::fs::read(path).unwrap();
    assert_eq!(
        format!("{:x}", Sha256::digest(&body)),
        "9a78c640d7d670fde8cb211b82cab852de5d4effe712c39a2fcb5c980d692b59"
    );
    let packet: Value = serde_json::from_slice(&body).unwrap();
    let mut count = 0;
    for case in packet["cases"].as_array().unwrap() {
        if case["target"] != "pandas.to_numeric" || case["expected"]["values"].is_null() {
            continue;
        }
        for (input, expected) in case["values"]
            .as_array()
            .unwrap()
            .iter()
            .zip(case["expected"]["values"].as_array().unwrap())
        {
            let parsed = row_text::parse(input.as_str().unwrap());
            if expected["classification"] == "nan" {
                assert!(parsed.is_none(), "Unexpected numeric prefix: {input}");
            } else if let Some(integer) = expected.as_i64() {
                let actual = parsed.expect("integer token");
                assert!(actual.integer_text);
                assert_eq!(actual.value, integer as f64);
            } else {
                let actual = parsed.expect("numeric token");
                let encoded = json!({"type":"float","hex":expected["hex"]});
                let Kind::Float(target) = Cell::from_capture(&encoded).unwrap().kind else {
                    panic!("float");
                };
                assert_eq!(actual.value.to_bits(), target.to_bits(), "{input}");
            }
            count += 1;
        }
    }
    assert_eq!(count, 25);
}
