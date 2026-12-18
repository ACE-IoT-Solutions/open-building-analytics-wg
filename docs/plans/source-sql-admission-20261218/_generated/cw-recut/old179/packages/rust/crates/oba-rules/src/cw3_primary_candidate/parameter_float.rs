//! Private CPython parameter float semantics, separate from pandas row parsing.
//! Unicode decimal property data: pinned CPython3.13.14 generated C tables.
use super::scalar::Kind;
use num_traits::ToPrimitive;

#[derive(Debug, PartialEq, Eq)]
pub(super) enum Error {
    Type,
    Value,
    Overflow,
    UnimplementedObject,
}

// Property data, not a generated evaluator. Every block is independently checked
// against the saved CPython C table's exact decimal flag/value records.
const DECIMAL_ZEROS: [u32; 68] = [
    0x30, 0x660, 0x6f0, 0x7c0, 0x966, 0x9e6, 0xa66, 0xae6, 0xb66, 0xbe6, 0xc66, 0xce6, 0xd66,
    0xde6, 0xe50, 0xed0, 0xf20, 0x1040, 0x1090, 0x17e0, 0x1810, 0x1946, 0x19d0, 0x1a80, 0x1a90,
    0x1b50, 0x1bb0, 0x1c40, 0x1c50, 0xa620, 0xa8d0, 0xa900, 0xa9d0, 0xa9f0, 0xaa50, 0xabf0, 0xff10,
    0x104a0, 0x10d30, 0x11066, 0x110f0, 0x11136, 0x111d0, 0x112f0, 0x11450, 0x114d0, 0x11650,
    0x116c0, 0x11730, 0x118e0, 0x11950, 0x11c50, 0x11d50, 0x11da0, 0x11f50, 0x16a60, 0x16ac0,
    0x16b50, 0x1d7ce, 0x1d7d8, 0x1d7e2, 0x1d7ec, 0x1d7f6, 0x1e140, 0x1e2f0, 0x1e4f0, 0x1e950,
    0x1fbf0,
];

fn unicode_space(code: u32) -> bool {
    matches!(
        code,
        0x85 | 0xa0 | 0x1680 | 0x2000..=0x200a | 0x2028 | 0x2029 | 0x202f | 0x205f | 0x3000
    )
}

fn ascii_space(character: char) -> bool {
    matches!(
        character,
        ' ' | '\t' | '\n' | '\r' | '\u{000b}' | '\u{000c}'
    )
}

fn transform(text: &str) -> Result<String, Error> {
    let mut output = String::with_capacity(text.len());
    for character in text.chars() {
        let code = character as u32;
        if code < 127 {
            output.push(character);
        } else if unicode_space(code) {
            output.push(' ');
        } else {
            let digit = DECIMAL_ZEROS
                .iter()
                .find_map(|zero| {
                    let difference = code.checked_sub(*zero)?;
                    (difference < 10).then_some(difference as u8)
                })
                .ok_or(Error::Value)?;
            output.push(char::from(b'0' + digit));
        }
    }
    Ok(output)
}

pub(super) fn text(text: &str) -> Result<f64, Error> {
    let ascii = transform(text)?;
    let bytes = ascii.as_bytes();
    let mut without_underscores = String::with_capacity(bytes.len());
    for (index, byte) in bytes.iter().enumerate() {
        if *byte == b'_' {
            if !index
                .checked_sub(1)
                .and_then(|index| bytes.get(index))
                .is_some_and(u8::is_ascii_digit)
                || !bytes.get(index + 1).is_some_and(u8::is_ascii_digit)
            {
                return Err(Error::Value);
            }
        } else {
            without_underscores.push(char::from(*byte));
        }
    }
    let literal = without_underscores.trim_matches(ascii_space);
    let (negative, magnitude) = if let Some(body) = literal.strip_prefix('-') {
        (true, body)
    } else {
        (false, literal.strip_prefix('+').unwrap_or(literal))
    };
    if magnitude.eq_ignore_ascii_case("nan") {
        return Ok(f64::NAN.copysign(if negative { -1.0 } else { 1.0 }));
    }
    if magnitude.eq_ignore_ascii_case("inf") || magnitude.eq_ignore_ascii_case("infinity") {
        return Ok(if negative {
            f64::NEG_INFINITY
        } else {
            f64::INFINITY
        });
    }
    // Rust's correctly rounded decimal parser accepts IEEE range outcomes.
    // Restrict its special lexical forms to the explicit CPython cases above.
    if magnitude.is_empty() || !magnitude.bytes().any(|byte| byte.is_ascii_digit()) {
        return Err(Error::Value);
    }
    literal.parse().map_err(|_| Error::Value)
}

pub(super) fn convert(value: &Kind) -> Result<f64, Error> {
    match value {
        Kind::Boolean(value) => Ok(f64::from(u8::from(*value))),
        Kind::Float(value) => Ok(*value),
        Kind::Integer(value) => value
            .to_f64()
            .filter(|value| value.is_finite())
            .ok_or(Error::Overflow),
        Kind::Text(value) => text(value),
        Kind::None | Kind::PandasNa | Kind::Nat => Err(Error::Type),
        Kind::Other(_) => Err(Error::UnimplementedObject),
    }
}
