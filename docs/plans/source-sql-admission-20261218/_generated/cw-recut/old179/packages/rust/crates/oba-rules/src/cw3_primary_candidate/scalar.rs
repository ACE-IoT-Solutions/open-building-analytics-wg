//! Private typed scalar ownership for already-constructed source frame inputs.
//! Original capture metadata are INPUT raw values, never a supplied assessment.
use num_bigint::BigInt;
use serde_json::Value;

#[derive(Debug, Clone)]
pub(super) enum Kind {
    None,
    PandasNa,
    Nat,
    Boolean(bool),
    Integer(BigInt),
    Float(f64),
    Text(String),
    /// Nonprimitive source values remain owned, not coerced at input admission.
    Other(Value),
}

#[derive(Debug, Clone)]
pub(super) struct Cell {
    pub kind: Kind,
    pub original: Value,
}

#[derive(Debug)]
pub(super) struct FixtureError(pub String);

impl Cell {
    pub fn from_capture(original: &Value) -> Result<Self, FixtureError> {
        let kind = match original {
            Value::Null => Kind::None,
            Value::Bool(value) => Kind::Boolean(*value),
            Value::String(value) => Kind::Text(value.clone()),
            Value::Number(number) => {
                let text = number.to_string();
                Kind::Integer(
                    text.parse()
                        .map_err(|_| FixtureError("Capture integer kind".into()))?,
                )
            }
            Value::Object(object) => match object.get("type").and_then(Value::as_str) {
                Some("NoneType") => Kind::None,
                Some("NAType") => Kind::PandasNa,
                Some("NaTType") => Kind::Nat,
                Some("float") => Kind::Float(read_hexadecimal(
                    object
                        .get("hex")
                        .and_then(Value::as_str)
                        .ok_or_else(|| FixtureError("Captured float hex".into()))?,
                )?),
                Some(
                    "bool" | "bool_" | "int8" | "int16" | "int32" | "int64" | "uint8" | "uint16"
                    | "uint32" | "uint64" | "float32" | "float64",
                ) => {
                    let nested = object
                        .get("value")
                        .ok_or_else(|| FixtureError("Captured scalar wrapper".into()))?;
                    Self::from_capture(nested)?.kind
                }
                _ => Kind::Other(original.clone()),
            },
            _ => Kind::Other(original.clone()),
        };
        Ok(Self {
            kind,
            original: original.clone(),
        })
    }

    pub fn missing(&self) -> bool {
        matches!(self.kind, Kind::None | Kind::PandasNa | Kind::Nat)
            || matches!(self.kind, Kind::Float(value) if value.is_nan())
    }
}

/// The private lab carrier uses Python float.hex's exact spelling, not a new raw
/// JSON transport. Structural failures are fixture errors, not native refusals.
fn read_hexadecimal(text: &str) -> Result<f64, FixtureError> {
    match text {
        "nan" => return Ok(f64::NAN),
        "inf" => return Ok(f64::INFINITY),
        "-inf" => return Ok(f64::NEG_INFINITY),
        _ => {}
    }
    let sign = if text.starts_with('-') { 1u64 << 63 } else { 0 };
    let positive = text.strip_prefix('-').unwrap_or(text);
    let (mantissa, exponent) = positive
        .strip_prefix("0x")
        .and_then(|body| body.split_once('p'))
        .ok_or_else(|| FixtureError("Capture hexadecimal float shape".into()))?;
    let exponent: i32 = exponent
        .parse()
        .map_err(|_| FixtureError("Capture float exponent".into()))?;
    let (whole, digits) = mantissa
        .split_once('.')
        .ok_or_else(|| FixtureError("Capture float mantissa".into()))?;
    if whole == "0" && digits == "0" && exponent == 0 {
        return Ok(f64::from_bits(sign));
    }
    if digits.len() != 13 {
        return Err(FixtureError("Capture float fraction length".into()));
    }
    let fraction = u64::from_str_radix(digits, 16)
        .map_err(|_| FixtureError("Capture float fraction".into()))?;
    let encoded = match whole {
        "0" if exponent == -1022 => 0,
        "1" if (-1022..=1023).contains(&exponent) => (exponent + 1023) as u64,
        _ => return Err(FixtureError("Capture float exponent range".into())),
    };
    Ok(f64::from_bits(sign | (encoded << 52) | fraction))
}
