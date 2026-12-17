//! Independent predeclared IEEE/integer/source-promotion controls, not outputs
//! obtained from this implementation or from a fresh source evaluator call.
use super::{
    arithmetic,
    numeric::{Column, Dtype, Number},
};

fn column(dtype: Dtype, values: Vec<Option<Number>>) -> Column {
    Column {
        dtype,
        nullable: false,
        values,
    }
}

#[test]
fn typed_wrap_and_cross_signedness() {
    for (bits, maximum, minimum) in [(8, 127, -128), (64, i64::MAX, i64::MIN)] {
        let left = column(Dtype::Signed(bits), vec![Some(Number::Signed(maximum))]);
        let right = column(Dtype::Signed(bits), vec![Some(Number::Signed(-1))]);
        let actual = arithmetic::subtract(&left, &right).unwrap();
        assert_eq!(actual.dtype, Dtype::Signed(bits));
        assert!(matches!(actual.values[0], Some(Number::Signed(value)) if value == minimum));
    }
    let left = column(Dtype::Unsigned(64), vec![Some(Number::Unsigned(1 << 63))]);
    let right = column(Dtype::Signed(64), vec![Some(Number::Signed(1))]);
    let actual = arithmetic::subtract(&left, &right).unwrap();
    assert_eq!(actual.dtype, Dtype::Float(64));
    assert!(
        matches!(actual.values[0], Some(Number::Float(value)) if value.to_bits() == 0x43e0000000000000)
    );
}

#[test]
fn weak_float_and_integer_precision_promotion() {
    for (bits, expected) in [(32, 16777216.0), (64, 16777217.0)] {
        let input = column(Dtype::Float(bits), vec![Some(Number::Float(16777216.0))]);
        let actual = arithmetic::with_float(&input, 1.0, true);
        assert_eq!(actual.dtype, Dtype::Float(bits));
        assert!(matches!(actual.values[0], Some(Number::Float(value)) if value == expected));
    }
    let left = column(Dtype::Float(32), vec![Some(Number::Float(16777216.0))]);
    for (bits, expected_bits, expected) in [(16, 32, 16777216.0), (32, 64, 16777217.0)] {
        let right = column(Dtype::Signed(bits), vec![Some(Number::Signed(-1))]);
        let actual = arithmetic::subtract(&left, &right).unwrap();
        assert_eq!(actual.dtype, Dtype::Float(expected_bits));
        assert!(matches!(actual.values[0], Some(Number::Float(value)) if value == expected));
    }
    // Python float is weak in comparison too, so 16777217 casts to f32 16777216.
    assert_eq!(
        arithmetic::compare_float(&left, 16777217.0, true),
        vec![Some(false)]
    );
    assert_eq!(
        arithmetic::compare_float(&left, 16777217.0, false),
        vec![Some(false)]
    );
}

#[test]
fn boolean_error_and_missing_mask_are_separate() {
    let boolean = column(Dtype::Boolean, vec![Some(Number::Boolean(true))]);
    assert_eq!(
        arithmetic::subtract(&boolean, &boolean).unwrap_err(),
        arithmetic::Error::BooleanSubtraction
    );
    let left = Column {
        dtype: Dtype::Signed(64),
        nullable: true,
        values: vec![None],
    };
    let right = column(Dtype::Signed(64), vec![Some(Number::Signed(1))]);
    let actual = arithmetic::subtract(&left, &right).unwrap();
    assert!(actual.nullable);
    assert!(actual.values[0].is_none());
    let left = column(Dtype::Float(64), vec![Some(Number::Float(f64::NAN))]);
    let actual = arithmetic::subtract(&left, &right).unwrap();
    assert!(!actual.nullable);
    assert!(matches!(actual.values[0], Some(Number::Float(value)) if value.is_nan()));
}
