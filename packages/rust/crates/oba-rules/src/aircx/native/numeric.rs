use num_bigint::BigInt;
use serde_json::{json, Value};
pub fn finite(v: f64) -> Option<f64> {
    v.is_finite().then_some(v)
}
pub fn sum(values: impl IntoIterator<Item = f64>) -> Option<f64> {
    let mut s = 0.0;
    for v in values {
        s = finite(s + v)?;
    }
    Some(s)
}
pub fn mean(values: &[f64]) -> Option<f64> {
    finite(sum(values.iter().copied())? / values.len() as f64)
}
pub fn convert(v: f64, unit: &str, group: &str) -> Option<f64> {
    match unit {
        "°C" => finite(finite(v * 1.8)? + 32.0),
        "K" => finite(v * 1.8),
        "Pa" => finite(
            v / if group == "hot-water" {
                6894.757293168
            } else {
                249.08891
            },
        ),
        _ => finite(v),
    }
}
pub fn inverse(v: f64, unit: &str) -> f64 {
    match unit {
        "°F" => (v - 32.0) / 1.8,
        "°F difference" => v / 1.8,
        "inH2O" => v * 249.08891,
        "psi" => v * 6894.757293168,
        _ => v,
    }
}
pub fn hex(v: f64) -> String {
    let b = v.to_bits();
    let sign = if b >> 63 != 0 { "-" } else { "" };
    let e = (b >> 52) & 2047;
    let m = b & ((1u64 << 52) - 1);
    if e == 0 && m == 0 {
        return format!("{sign}0x0.0p+0");
    }
    let exponent = if e == 0 { -1022 } else { e as i32 - 1023 };
    format!(
        "{sign}0x{}.{m:013x}p{exponent:+}",
        if e == 0 { 0 } else { 1 }
    )
}
pub fn available(v: f64, unit: &str) -> Value {
    json!({"state":"available","value":v,"wireHex":hex(v),"unit":unit})
}
pub fn absent(unit: &str, reason: &str, skipped: bool) -> Value {
    json!({"state":if skipped {"not_evaluated"} else {"unavailable"},"reason":reason,"unit":unit})
}
/// Compare integer microticks to the exact positive binary64 seconds rational.
pub fn duration(ticks: i64, seconds: f64) -> std::cmp::Ordering {
    let b = seconds.to_bits();
    let exp = ((b >> 52) & 2047) as i32;
    let sig = (b & ((1u64 << 52) - 1)) | if exp == 0 { 0 } else { 1u64 << 52 };
    let power = if exp == 0 { -1074 } else { exp - 1023 - 52 };
    let mut lhs = BigInt::from(ticks);
    let mut rhs = BigInt::from(sig) * 1_000_000u32;
    if power >= 0 {
        rhs <<= power as usize;
    } else {
        lhs <<= (-power) as usize;
    }
    lhs.cmp(&rhs)
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn ieee_format_and_exact_timer() {
        assert_eq!(hex(-0.0), "-0x0.0p+0");
        assert_eq!(hex(f64::from_bits(1)), "0x0.0000000000001p-1022");
        assert_eq!(duration(1, 0.000001), std::cmp::Ordering::Greater);
        assert_eq!(duration(1_000_000, 1.0), std::cmp::Ordering::Equal);
    }
}
