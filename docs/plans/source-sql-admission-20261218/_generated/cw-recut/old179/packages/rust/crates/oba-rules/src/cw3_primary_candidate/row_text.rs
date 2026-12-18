//! Private pandas3.1.1 row-text conversion, NOT CPython parameter float().
//! Pinned floatify/tokenizer/fast_float8.2.10: plus fallback and ASCII space matter.

pub(super) struct Parsed {
    pub value: f64,
    pub integer_text: bool,
}

fn space(byte: u8) -> bool {
    matches!(byte, b' ' | b'\t' | b'\n' | b'\r' | 0x0b | 0x0c)
}

pub(super) fn parse(text: &str) -> Option<Parsed> {
    let (negative, special) = if let Some(rest) = text.strip_prefix('-') {
        (true, rest)
    } else {
        (false, text.strip_prefix('+').unwrap_or(text))
    };
    // Source special fallback sees ORIGINAL bytes, without trimming.
    if special.eq_ignore_ascii_case("inf") || special.eq_ignore_ascii_case("infinity") {
        return Some(Parsed {
            value: if negative {
                f64::NEG_INFINITY
            } else {
                f64::INFINITY
            },
            integer_text: false,
        });
    }
    let text = text.trim_matches(|character: char| character.is_ascii() && space(character as u8));
    if text.starts_with('+') {
        return legacy(text);
    }
    let first = text.strip_prefix('-').unwrap_or(text).as_bytes();
    let numeric_start = first.first().is_some_and(u8::is_ascii_digit)
        || first.first() == Some(&b'.') && first.get(1).is_some_and(u8::is_ascii_digit);
    if !numeric_start {
        return None;
    }
    let value = text.parse::<f64>().ok()?;
    Some(Parsed {
        value,
        integer_text: !text.bytes().any(|byte| matches!(byte, b'.' | b'e' | b'E')),
    })
}

fn power10(exponent: usize) -> f64 {
    // Same correctly-rounded constants as source e[0..308], NOT powi's
    // different operation sequence. No assessment/input/output cache.
    debug_assert!(exponent <= 308);
    format!("1e{exponent}")
        .parse()
        .expect("bounded decimal power")
}

fn exponent(bytes: &[u8], start: usize) -> Option<(i64, usize, bool)> {
    let mut position = start;
    while bytes.get(position).is_some_and(|byte| space(*byte)) {
        position += 1;
    }
    let negative = bytes.get(position) == Some(&b'-');
    if matches!(bytes.get(position), Some(b'-' | b'+')) {
        position += 1;
    }
    let digits = position;
    let limit = if negative {
        1u64 << 63
    } else {
        i64::MAX as u64
    };
    let mut number = 0u64;
    let mut overflow = false;
    while let Some(byte) = bytes.get(position).filter(|byte| byte.is_ascii_digit()) {
        let next = number
            .checked_mul(10)
            .and_then(|value| value.checked_add((*byte - b'0') as u64));
        if let Some(value) = next.filter(|value| *value <= limit) {
            number = value;
        } else {
            number = limit;
            overflow = true;
        }
        position += 1;
    }
    if position == digits {
        return None;
    }
    let signed = if negative {
        if number == 1u64 << 63 {
            i64::MIN
        } else {
            -(number as i64)
        }
    } else {
        number as i64
    };
    Some((signed, position, overflow))
}

fn legacy(text: &str) -> Option<Parsed> {
    let bytes = text.as_bytes();
    let mut position = 0usize;
    let negative = bytes.first() == Some(&b'-');
    if matches!(bytes.first(), Some(b'-' | b'+')) {
        position += 1;
    }
    let (mut mantissa, mut digits) = (0u64, 0usize);
    let (mut scale, mut decimals) = (0i64, 0i64);
    let mut saw_digit = false;
    let mut integer_text = true;
    while bytes.get(position) == Some(&b'0') {
        saw_digit = true;
        position += 1;
    }
    while let Some(byte) = bytes.get(position).filter(|byte| byte.is_ascii_digit()) {
        if digits < 17 {
            mantissa = mantissa * 10 + (*byte - b'0') as u64;
            digits += 1;
        } else {
            scale += 1;
        }
        position += 1;
    }
    if bytes.get(position) == Some(&b'.') {
        integer_text = false;
        position += 1;
        if digits == 0 {
            while bytes.get(position) == Some(&b'0') {
                saw_digit = true;
                position += 1;
                decimals += 1;
            }
        }
        while digits < 17 {
            let Some(byte) = bytes.get(position).filter(|byte| byte.is_ascii_digit()) else {
                break;
            };
            mantissa = mantissa * 10 + (*byte - b'0') as u64;
            position += 1;
            digits += 1;
            decimals += 1;
        }
        if digits >= 17 {
            while bytes.get(position).is_some_and(u8::is_ascii_digit) {
                position += 1;
            }
        }
        scale -= decimals;
    }
    if digits == 0 && !saw_digit {
        return None;
    }
    let mut value = mantissa as f64;
    if negative {
        value = -value;
    }
    if matches!(bytes.get(position), Some(b'e' | b'E')) {
        integer_text = false;
        if let Some((extra, end, overflow)) = exponent(bytes, position + 1) {
            scale = if overflow {
                extra
            } else {
                scale.checked_add(extra).unwrap_or(extra)
            };
            position = end;
        }
    }
    while bytes.get(position).is_some_and(|byte| space(*byte)) {
        position += 1;
    }
    if position != bytes.len() {
        return None;
    }
    if scale > 308 {
        value = if value == 0.0 {
            0.0
        } else if value < 0.0 {
            f64::NEG_INFINITY
        } else {
            f64::INFINITY
        };
    } else if scale > 0 {
        value *= power10(scale as usize);
    } else if scale < -308 {
        if scale < -616 {
            value = 0.0;
        } else {
            value /= power10((-308 - scale) as usize);
            value /= power10(308);
        }
    } else {
        value /= power10((-scale) as usize);
    }
    Some(Parsed {
        value,
        integer_text,
    })
}
