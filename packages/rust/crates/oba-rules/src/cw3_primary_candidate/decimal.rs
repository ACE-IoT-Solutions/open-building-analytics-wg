//! Private Python-style decimal round/one-decimal notes substrate.
//! Handwritten nearest decimal lattice from the exact input binary64 rational;
//! do not multiply in binary64 and call f64::round (different ties/precision).

use crate::openfdd_profile::{error::Result, numeric::ratio_f64};
use num_bigint::BigInt;
use num_integer::Integer;
use num_traits::Zero;

fn scaled_integer(value: f64, digits: i32) -> BigInt {
    debug_assert!(value.is_finite());
    let bits = value.to_bits();
    let encoded_exp = ((bits >> 52) & 0x7ff) as i32;
    let fraction = bits & ((1u64 << 52) - 1);
    let (mantissa, exponent) = if encoded_exp == 0 {
        (fraction, -1074)
    } else {
        (fraction | (1u64 << 52), encoded_exp - 1023 - 52)
    };
    let mut numerator = BigInt::from(mantissa);
    let mut denominator = BigInt::from(1u8);
    if exponent >= 0 {
        numerator <<= exponent as usize;
    } else {
        denominator <<= (-exponent) as usize;
    }
    if digits >= 0 {
        numerator *= BigInt::from(10u8).pow(digits as u32);
    } else {
        denominator *= BigInt::from(10u8).pow((-digits) as u32);
    }
    let (mut integer, remainder) = numerator.div_rem(&denominator);
    let twice = remainder * 2;
    if twice > denominator || twice == denominator && integer.is_odd() {
        integer += 1;
    }
    integer
}

pub(crate) fn round(value: f64, digits: i32) -> Result<f64> {
    if !value.is_finite() || digits > 323 {
        return Ok(value);
    }
    if digits < -308 {
        return Ok(0.0_f64.copysign(value));
    }
    let mut integer = scaled_integer(value, digits);
    if integer.is_zero() {
        return Ok(0.0_f64.copysign(value));
    }
    if value.is_sign_negative() {
        integer = -integer;
    }
    if digits >= 0 {
        ratio_f64(integer, BigInt::from(10u8).pow(digits as u32))
    } else {
        ratio_f64(
            integer * BigInt::from(10u8).pow((-digits) as u32),
            BigInt::from(1u8),
        )
    }
}

pub(crate) fn one_decimal(value: f64) -> String {
    if value.is_nan() {
        return "nan".into();
    }
    if value.is_infinite() {
        return if value.is_sign_negative() {
            "-inf"
        } else {
            "inf"
        }
        .into();
    }
    let integer = scaled_integer(value, 1);
    let (whole, fraction) = integer.div_rem(&BigInt::from(10u8));
    let sign = if value.is_sign_negative() { "-" } else { "" };
    format!("{sign}{whole}.{fraction}")
}
