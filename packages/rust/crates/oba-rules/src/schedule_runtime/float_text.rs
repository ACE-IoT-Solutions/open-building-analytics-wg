//! Native float8 text parsing for the fixed PG profile's occupancy helper.
//! PG float.c accepts C99 hexadecimal forms when strtod accepts them.
use num_bigint::{BigInt, Sign};
use num_traits::{ToPrimitive, Zero};
pub fn parse(text: &str) -> Option<f64> {
    let s = text.trim_matches(|c: char| c.is_ascii_whitespace() || c == '\u{000b}');
    let lower = s.to_ascii_lowercase();
    match lower.as_str() {
        "-infinity" | "-inf" => return Some(f64::NEG_INFINITY),
        "infinity" | "+infinity" | "inf" | "+inf" => return Some(f64::INFINITY),
        _ => {}
    }
    let unsigned = lower.strip_prefix(['+', '-']).unwrap_or(&lower);
    if unsigned == "nan"
        || unsigned
            .strip_prefix("nan(")
            .and_then(|x| x.strip_suffix(')'))
            .is_some_and(|x| x.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'_'))
    {
        return Some(f64::NAN);
    }
    if let Some(body) = unsigned.strip_prefix("0x") {
        let (mantissa, exponent) = body.split_once('p').unwrap_or((body, "0"));
        let exponent_digits = exponent.strip_prefix(['+', '-']).unwrap_or(exponent);
        if exponent_digits.is_empty() || !exponent_digits.bytes().all(|b| b.is_ascii_digit()) {
            return None;
        }
        let mut parts = mantissa.split('.');
        let whole = parts.next()?;
        let fraction = parts.next().unwrap_or("");
        if parts.next().is_some()
            || whole.is_empty() && fraction.is_empty()
            || !whole
                .bytes()
                .chain(fraction.bytes())
                .all(|b| b.is_ascii_hexdigit())
        {
            return None;
        }
        let digits = format!("{whole}{fraction}");
        let mut coefficient = BigInt::parse_bytes(digits.as_bytes(), 16)?;
        if coefficient.is_zero() {
            return Some(if lower.starts_with('-') { -0.0 } else { 0.0 });
        }
        if lower.starts_with('-') {
            coefficient = -coefficient;
        }
        let exponent = BigInt::parse_bytes(exponent.as_bytes(), 10)?;
        let shift = exponent - BigInt::from(fraction.len()) * 4_u8;
        // Bounds only shortcut values already beyond float8 range.
        let final_exponent = BigInt::from(coefficient.bits()) - 1_u8 + &shift;
        if final_exponent < BigInt::from(-1075) || final_exponent > BigInt::from(1023) {
            return None;
        }
        let magnitude = shift.magnitude().to_u64()?;
        let (numerator, denominator) = if shift.sign() != Sign::Minus {
            (coefficient << magnitude, BigInt::from(1))
        } else {
            (coefficient, BigInt::from(1) << magnitude)
        };
        return crate::schedule_runtime::numeric::ratio_f64(numerator, denominator)
            .ok()
            .filter(|v| *v != 0.0);
    }
    let value = s.parse::<f64>().ok().filter(|v| v.is_finite())?;
    if value == 0.0
        && s.split(['e', 'E'])
            .next()?
            .bytes()
            .any(|b| (b'1'..=b'9').contains(&b))
    {
        return None;
    }
    Some(value)
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn caught_and_special_paths() {
        assert!(parse("1e99999").is_none());
        assert!(parse("1e-99999").is_none());
        assert_eq!(parse("-Infinity"), Some(f64::NEG_INFINITY));
        assert!(parse("NaN").unwrap().is_nan());
        assert_eq!(parse("0x1p-5"), Some(0.03125));
        assert_eq!(parse("\u{000b}0.01\t"), Some(0.01));
    }

    #[test]
    fn hexadecimal_zero_has_no_exponent_integer_limit() {
        // Independent PG17.12/16b helper observations; preserve the sign of zero.
        for (text, bits) in [
            ("0x0p2147483648", 0_u64),
            ("-0x0p2147483648", 0x8000_0000_0000_0000),
            ("+0x0p-2147483649", 0),
            ("-0x.000p-2147483649", 0x8000_0000_0000_0000),
        ] {
            assert_eq!(parse(text).map(f64::to_bits), Some(bits), "{text}");
        }
    }

    #[test]
    fn hexadecimal_zero_still_requires_complete_exponent_syntax() {
        for text in ["0x0p", "0x0p+", "0x0p--2147483648", "0x0p2147483648x"] {
            assert!(parse(text).is_none(), "{text}");
        }
    }

    #[test]
    fn nonzero_hexadecimal_range_failures_remain_refusals() {
        for text in ["0x1p2147483648", "-0x1p-2147483649"] {
            assert!(parse(text).is_none(), "{text}");
        }
    }
}
