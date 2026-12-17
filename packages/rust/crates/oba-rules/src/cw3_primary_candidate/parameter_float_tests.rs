//! Scalar grammar tests from frozen source/data and independent pre-call controls.
use super::{
    parameter_float::{self, Error},
    scalar::Kind,
};
use num_bigint::BigInt;
use serde_json::Value;
use sha2::{Digest, Sha256};

#[test]
fn unicode_decimal_property_data_and_grammar() {
    let root = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("_generated/test-fixtures");
    let data: Value = serde_json::from_slice(&std::fs::read(root.join("docs/evidence/cw3-primary-native-private-20261217/_generated/cpython-unicode-source/decimal-data.json")).unwrap()).unwrap();
    let source = std::fs::read(root.join("docs/evidence/cw3-primary-native-private-20261217/_generated/cpython-unicode-source/Objects/unicodetype_db.h")).unwrap();
    assert_eq!(
        data["sourceSha256"],
        format!("{:x}", Sha256::digest(source))
    );
    let mut count = 0;
    for zero in data["tenDigitBlockZeros"].as_array().unwrap() {
        for digit in 0..10 {
            let character = char::from_u32(zero.as_u64().unwrap() as u32 + digit).unwrap();
            assert_eq!(
                parameter_float::text(&character.to_string()).unwrap(),
                f64::from(digit)
            );
            count += 1;
        }
    }
    assert_eq!(count, 680);
    for (text, expected) in [
        ("\u{a0}١٢\u{a0}", 12.0_f64),
        ("１２", 12.0),
        ("1_2.5_0", 12.5),
        ("0.100000000000000014", 0.10000000000000002),
        ("+0.100000000000000014", 0.10000000000000002),
    ] {
        assert_eq!(
            parameter_float::text(text).unwrap().to_bits(),
            expected.to_bits()
        );
    }
    for text in [
        "\u{1c}1", "_1", "1_", "1__2", "1_e2", "1._0", "0x1p0", "1\0", "²", "1 2",
    ] {
        assert_eq!(
            parameter_float::text(text).unwrap_err(),
            Error::Value,
            "{text:?}"
        );
    }
}

#[test]
fn ieee_range_and_actual_scalar_kind_controls() {
    for text in ["Inf", "+INFINITY", "1e400"] {
        assert_eq!(parameter_float::text(text).unwrap(), f64::INFINITY);
    }
    assert_eq!(parameter_float::text("-INF").unwrap(), f64::NEG_INFINITY);
    assert!(parameter_float::text("-NaN").unwrap().is_sign_negative());
    assert_eq!(
        parameter_float::text("-1e-1000").unwrap().to_bits(),
        1u64 << 63
    );
    assert_eq!(
        parameter_float::convert(&Kind::Integer(BigInt::from(1) << 2000)).unwrap_err(),
        Error::Overflow
    );
    for value in [Kind::None, Kind::PandasNa, Kind::Nat] {
        assert_eq!(parameter_float::convert(&value).unwrap_err(), Error::Type);
    }
    assert_eq!(parameter_float::convert(&Kind::Boolean(true)).unwrap(), 1.0);
    assert_eq!(
        parameter_float::convert(&Kind::Float(-0.0))
            .unwrap()
            .to_bits(),
        1u64 << 63
    );
    assert_eq!(
        parameter_float::convert(&Kind::Text("1.5".into())).unwrap(),
        1.5
    );
    assert_eq!(
        parameter_float::convert(&Kind::Other(Value::Array(vec![]))).unwrap_err(),
        Error::UnimplementedObject
    );
}
