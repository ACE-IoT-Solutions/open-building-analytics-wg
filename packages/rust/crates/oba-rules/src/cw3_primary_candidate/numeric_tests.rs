//! Bind pre-native hand properties to typed column output, not candidate goldens.
use super::{
    frame::Series,
    numeric::{Column, Dtype, Error, Number},
    scalar::{Cell, Kind},
};
use serde_json::{json, Value};
use sha2::{Digest, Sha256};

fn series(dtype: &str, inputs: &[Value]) -> Series {
    Series {
        name: Value::Null,
        dtype: dtype.to_owned(),
        index: Value::Null,
        values: inputs
            .iter()
            .map(|value| Cell::from_capture(value).unwrap())
            .collect(),
    }
}

fn compare(actual: &Column, expected: &Value) {
    let name = match actual.dtype {
        Dtype::Float(64) => "float64",
        Dtype::Signed(64) => "int64",
        _ => panic!("Different dtype from frozen hand"),
    };
    assert_eq!(expected["dtype"], name);
    let targets = expected["values"].as_array().unwrap();
    assert_eq!(actual.values.len(), targets.len());
    for (value, target) in actual.values.iter().zip(targets) {
        let value = value.as_ref().unwrap();
        if let Some(integer) = target.as_i64() {
            assert!(matches!(value, Number::Signed(actual) if *actual == integer));
        } else if target["classification"] == "nan" {
            assert!(matches!(value, Number::Float(actual) if actual.is_nan()));
        } else {
            let Kind::Float(target) =
                Cell::from_capture(&json!({"type":"float","hex":target["hex"]}))
                    .unwrap()
                    .kind
            else {
                panic!("Frozen float");
            };
            assert!(matches!(value, Number::Float(actual) if actual.to_bits() == target.to_bits()));
        }
    }
}

#[test]
fn numeric_seven_original_hand_columns() {
    let root = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("_generated/test-fixtures");
    let bytes = std::fs::read(root.join(
        "docs/evidence/cw3-primary-native-private-20261217/_generated/numeric-dtype-controls.json",
    ))
    .unwrap();
    assert_eq!(
        format!("{:x}", Sha256::digest(&bytes)),
        "9a78c640d7d670fde8cb211b82cab852de5d4effe712c39a2fcb5c980d692b59"
    );
    let controls: Value = serde_json::from_slice(&bytes).unwrap();
    let mut count = 0;
    for case in controls["cases"].as_array().unwrap() {
        if case["target"] != "pandas.to_numeric" {
            continue;
        }
        let input = series(
            case["dtype"].as_str().unwrap(),
            case["values"].as_array().unwrap(),
        );
        let result = Column::from_series(&input);
        if case["expected"]["exceptionClass"] == "OverflowError" {
            assert_eq!(result.unwrap_err(), Error::Overflow);
        } else {
            compare(&result.unwrap(), &case["expected"]);
        }
        count += 1;
    }
    assert_eq!(count, 7);
}

#[test]
fn substrate_independent_object_mixture() {
    let root = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("_generated/test-fixtures");
    let bytes = std::fs::read(
        root.join("docs/evidence/cw3-primary-substrate-20261217/_generated/controls.json"),
    )
    .unwrap();
    assert_eq!(
        format!("{:x}", Sha256::digest(&bytes)),
        "2bddfdb8257e92fef53f110b1babfed7617cb5c129db298c858e33043413e939"
    );
    let controls: Value = serde_json::from_slice(&bytes).unwrap();
    let case = controls["cases"]
        .as_array()
        .unwrap()
        .iter()
        .find(|case| case["id"] == "object-numeric-coercion")
        .unwrap();
    let input = series("object", case["input"]["values"].as_array().unwrap());
    compare(&Column::from_series(&input).unwrap(), &case["expected"]);
}

#[test]
fn independently_declared_numeric_storage_and_masks() {
    let input = series(
        "boolean",
        &[json!(true), json!({"type":"NAType"}), json!(false)],
    );
    let actual = Column::from_series(&input).unwrap();
    assert_eq!(actual.dtype, Dtype::Boolean);
    assert!(actual.nullable);
    assert!(matches!(actual.values[0], Some(Number::Boolean(true))));
    assert!(actual.values[1].is_none());
    assert!(matches!(actual.values[2], Some(Number::Boolean(false))));
    let unsigned: Value = serde_json::from_str("9223372036854775808").unwrap();
    let input = series("object", std::slice::from_ref(&unsigned));
    let actual = Column::from_series(&input).unwrap();
    assert_eq!(actual.dtype, Dtype::Unsigned(64));
    assert!(!actual.nullable);
    assert!(matches!(
        actual.values[0],
        Some(Number::Unsigned(9223372036854775808))
    ));
    let actual = Column::from_series(&series("object", &[unsigned, json!(-1)])).unwrap();
    assert_eq!(actual.dtype, Dtype::Float(64));
    assert!(!actual.nullable);
    assert!(
        matches!(actual.values[0], Some(Number::Float(value)) if value.to_bits() == 0x43e0000000000000)
    );
    assert!(matches!(actual.values[1], Some(Number::Float(value)) if value == -1.0));
}
