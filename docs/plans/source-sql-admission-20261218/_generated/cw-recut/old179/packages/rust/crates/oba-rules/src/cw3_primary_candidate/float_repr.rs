//! Private original-Python observation representation, not scientific arithmetic.
//! Derived numbers are encoded from their own bits, never from expected bodies.

pub(super) fn hexadecimal(value: f64) -> String {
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
    let sign = if value.is_sign_negative() { "-" } else { "" };
    if value == 0.0 {
        return format!("{sign}0x0.0p+0");
    }
    let bits = value.to_bits();
    let encoded = ((bits >> 52) & 0x7ff) as i32;
    let fraction = bits & ((1u64 << 52) - 1);
    let (whole, exponent) = if encoded == 0 {
        (0, -1022)
    } else {
        (1, encoded - 1023)
    };
    format!("{sign}0x{whole}.{fraction:013x}p{exponent:+}")
}

pub(super) fn decimal(value: f64) -> String {
    if !value.is_finite() {
        return hexadecimal(value);
    }
    if value == 0.0 {
        return if value.is_sign_negative() {
            "-0.0"
        } else {
            "0.0"
        }
        .into();
    }
    let text = ryu::Buffer::new().format_finite(value).to_owned();
    let sign = if value.is_sign_negative() { "-" } else { "" };
    let positive = text.trim_start_matches('-');
    let (mantissa, suffix) = match positive.split_once('e') {
        Some((mantissa, exponent)) => (mantissa, exponent.parse::<i32>().expect("ryu exponent")),
        None => (positive, 0),
    };
    let position = mantissa.find('.').unwrap_or(mantissa.len());
    let unscaled = mantissa.replace('.', "");
    let leading = unscaled.len() - unscaled.trim_start_matches('0').len();
    let digits = unscaled.trim_start_matches('0').trim_end_matches('0');
    let exponent = suffix + position as i32 - leading as i32 - 1;
    if !(-4..16).contains(&exponent) {
        let mantissa = if digits.len() == 1 {
            digits.to_owned()
        } else {
            format!("{}.{}", &digits[..1], &digits[1..])
        };
        let direction = if exponent >= 0 { '+' } else { '-' };
        return format!("{sign}{mantissa}e{direction}{:02}", exponent.abs());
    }
    if exponent < 0 {
        return format!("{sign}0.{}{digits}", "0".repeat((-exponent - 1) as usize));
    }
    let point = (exponent + 1) as usize;
    if digits.len() <= point {
        format!("{sign}{digits}{}.0", "0".repeat(point - digits.len()))
    } else {
        format!("{sign}{}.{}", &digits[..point], &digits[point..])
    }
}

pub(super) fn captured(value: f64) -> serde_json::Value {
    serde_json::json!({"type":"float", "hex":hexadecimal(value),
                       "decimal":decimal(value), "finite":value.is_finite()})
}
