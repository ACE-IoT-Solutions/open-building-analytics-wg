//! Clock-only exact tick-to-binary64 conversion.
use super::error::{Error, Result};
use num_bigint::BigInt;
use num_integer::Integer;
use num_traits::{Signed, ToPrimitive, Zero};
/// One correctly rounded rational-to-binary64 operation, avoiding double rounding operands.
pub fn ratio_f64(n: BigInt, d: BigInt) -> Result<f64> {
    if n.bits() > 13606 || d.bits() > 13606 {
        return Err(Error::new(
            "numeric_profile_limit",
            "Exact ratio work bound exceeded",
        ));
    }
    if d.is_zero() {
        return Err(Error::new(
            "division_by_zero",
            "Exact ratio denominator zero",
        ));
    }
    if n.is_zero() {
        return Ok(0.0);
    }
    let negative = n.sign() != d.sign();
    let n = n.abs();
    let d = d.abs();
    let mut exponent = n.bits() as i32 - d.bits() as i32;
    let below = if exponent >= 0 {
        n < (&d << exponent as usize)
    } else {
        (&n << (-exponent) as usize) < d
    };
    if below {
        exponent -= 1;
    }
    if exponent > 1023 {
        return Err(Error::new("float_overflow", "Exact ratio exceeds binary64"));
    }
    let shift = if exponent < -1022 {
        1074
    } else {
        52 - exponent
    };
    let (a, b) = if shift >= 0 {
        (n << shift as usize, d)
    } else {
        (n, d << (-shift) as usize)
    };
    let (mut q, r) = a.div_rem(&b);
    let twice = &r * 2;
    if twice > b || twice == b && q.is_odd() {
        q += 1;
    }
    let q = q
        .to_u64()
        .ok_or_else(|| Error::new("float_overflow", "Exact ratio significand"))?;
    let mut bits = if exponent < -1022 {
        q
    } else {
        let mut e = exponent;
        let mut sig = q;
        if sig == 1u64 << 53 {
            sig >>= 1;
            e += 1;
        }
        if e > 1023 {
            return Err(Error::new("float_overflow", "Exact ratio rounded overflow"));
        }
        ((e + 1023) as u64) << 52 | (sig - (1u64 << 52))
    };
    if negative {
        bits |= 1u64 << 63;
    }
    Ok(f64::from_bits(bits))
}
pub fn seconds(ticks: i128) -> Result<f64> {
    ratio_f64(BigInt::from(ticks), BigInt::from(1_000_000))
}
