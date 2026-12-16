use super::*;
use serde::de::value::{Error, F64Deserializer, MapDeserializer, SeqDeserializer};

#[test]
fn ordinary_map_and_duplicate_keys_keep_owned_object_kind() {
    let pairs = vec![
        ("z", "first"),
        ("$serde_json::private::Number", "1.7"),
        ("line\n/key~", "escaped"),
        ("z", "last"),
    ];
    let object = ValueSeed
        .deserialize(MapDeserializer::<_, Error>::new(pairs.into_iter()))
        .unwrap();
    assert!(object.is_object());
    assert_eq!(object["$serde_json::private::Number"], "1.7");
    assert_eq!(object["line\n/key~"], "escaped");
    assert_eq!(object["z"], "last");
    assert_eq!(
        object
            .as_object()
            .unwrap()
            .keys()
            .map(String::as_str)
            .collect::<Vec<_>>(),
        ["$serde_json::private::Number", "line\n/key~", "z"]
    );
}

#[test]
fn primitives_keep_number_width_signed_zero_and_nonfinite_null() {
    for number in [-0.0, 0.0, 1.7, f64::MIN_POSITIVE, f64::MAX] {
        let value = ValueSeed
            .deserialize(F64Deserializer::<Error>::new(number))
            .unwrap();
        assert_eq!(value.as_f64().unwrap().to_bits(), number.to_bits());
    }
    for number in [f64::NAN, f64::INFINITY, f64::NEG_INFINITY] {
        assert_eq!(
            ValueSeed
                .deserialize(F64Deserializer::<Error>::new(number))
                .unwrap(),
            Value::Null
        );
    }
    assert_eq!(
        ValueVisitor.visit_i64::<Error>(i64::MIN).unwrap().as_i64(),
        Some(i64::MIN)
    );
    assert_eq!(
        ValueVisitor.visit_u64::<Error>(u64::MAX).unwrap().as_u64(),
        Some(u64::MAX)
    );
}

#[test]
fn sequence_values_use_primitive_callbacks() {
    let sequence = ValueSeed
        .deserialize(SeqDeserializer::<_, Error>::new([1i64, -1, 0].into_iter()))
        .unwrap();
    assert_eq!(sequence, serde_json::json!([1, -1, 0]));
}
