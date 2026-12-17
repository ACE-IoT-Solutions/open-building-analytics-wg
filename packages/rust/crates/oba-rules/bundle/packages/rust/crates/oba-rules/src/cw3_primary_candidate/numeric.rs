//! Private numeric-column stage: preserve dtype before arithmetic.
//! pandas3.1.1 tools/numeric.py + lib.pyx maybe_convert_numeric(errors='coerce').
//! No public ingress or scientific refusal is defined by this internal stage.
use super::{frame::Series, row_text, scalar::Kind};
use num_bigint::BigInt;
use num_traits::{FromPrimitive, ToPrimitive};

#[derive(Clone, Debug, PartialEq, Eq)]
pub(super) enum Dtype {
    Boolean,
    Signed(u8),
    Unsigned(u8),
    Float(u8),
}

#[derive(Clone, Debug)]
pub(super) enum Number {
    Boolean(bool),
    Signed(i64),
    Unsigned(u64),
    Float(f64),
}

#[derive(Clone, Debug)]
pub(super) struct Column {
    pub dtype: Dtype,
    pub nullable: bool,
    pub values: Vec<Option<Number>>,
}

#[derive(Debug, PartialEq, Eq)]
pub(super) enum Error {
    Overflow,
    /// Implementation work remaining, never converted into a detector result.
    UnimplementedDtype(String),
    FixtureKind,
}

fn dtype(name: &str) -> Option<(Dtype, bool)> {
    let nullable = name.as_bytes().first().is_some_and(u8::is_ascii_uppercase) || name == "boolean";
    let lower = name.to_ascii_lowercase();
    let kind = if matches!(lower.as_str(), "bool" | "boolean") {
        Dtype::Boolean
    } else if let Some(bits) = lower.strip_prefix("uint") {
        Dtype::Unsigned(bits.parse().ok()?)
    } else if let Some(bits) = lower.strip_prefix("int") {
        Dtype::Signed(bits.parse().ok()?)
    } else if let Some(bits) = lower.strip_prefix("float") {
        Dtype::Float(bits.parse().ok()?)
    } else {
        return None;
    };
    match kind {
        Dtype::Signed(8 | 16 | 32 | 64)
        | Dtype::Unsigned(8 | 16 | 32 | 64)
        | Dtype::Float(32 | 64)
        | Dtype::Boolean => Some((kind, nullable)),
        _ => None,
    }
}

impl Column {
    pub fn from_series(series: &Series) -> Result<Self, Error> {
        if let Some((kind, nullable)) = dtype(&series.dtype) {
            let mut values = Vec::with_capacity(series.values.len());
            for cell in &series.values {
                let value = match (&kind, &cell.kind) {
                    (_, Kind::None | Kind::PandasNa) if nullable => None,
                    (Dtype::Boolean, Kind::Boolean(value)) => Some(Number::Boolean(*value)),
                    (Dtype::Signed(_), Kind::Integer(value)) => {
                        Some(Number::Signed(value.to_i64().ok_or(Error::FixtureKind)?))
                    }
                    (Dtype::Unsigned(_), Kind::Integer(value)) => {
                        Some(Number::Unsigned(value.to_u64().ok_or(Error::FixtureKind)?))
                    }
                    (Dtype::Float(_), Kind::Float(value)) => Some(Number::Float(*value)),
                    _ => return Err(Error::FixtureKind),
                };
                values.push(value);
            }
            return Ok(Self {
                dtype: kind,
                nullable,
                values,
            });
        }
        if series.dtype != "object" && series.dtype != "str" {
            return Err(Error::UnimplementedDtype(series.dtype.clone()));
        }
        object(
            &series
                .values
                .iter()
                .map(|cell| &cell.kind)
                .collect::<Vec<_>>(),
        )
    }
}

fn integer_float(value: &BigInt) -> Result<f64, Error> {
    // Cython assigns the Python int to its float buffer BEFORE integer inference.
    value
        .to_f64()
        .filter(|number| number.is_finite())
        .ok_or(Error::Overflow)
}

fn integer_text(text: &str) -> Option<BigInt> {
    let trimmed = text.trim_matches(|character: char| {
        matches!(
            character,
            ' ' | '\t' | '\n' | '\r' | '\u{000b}' | '\u{000c}'
        )
    });
    trimmed.strip_prefix('+').unwrap_or(trimmed).parse().ok()
}

fn fast_integer(values: &[&Kind]) -> Option<Vec<Option<Number>>> {
    if !matches!(values.first(), Some(Kind::Integer(_))) {
        return None;
    }
    values
        .iter()
        .map(|cell| {
            let value = match cell {
                Kind::Integer(value) => value.to_i64()?,
                Kind::Boolean(value) => i64::from(*value),
                Kind::Float(value) if value.is_finite() => {
                    let value_as_integer = BigInt::from_f64(*value)?;
                    if integer_float(&value_as_integer).ok()? != *value {
                        return None;
                    }
                    value_as_integer.to_i64()?
                }
                _ => return None,
            };
            Some(Some(Number::Signed(value)))
        })
        .collect()
}

fn object(values: &[&Kind]) -> Result<Column, Error> {
    if let Some(values) = fast_integer(values) {
        return Ok(Column {
            dtype: Dtype::Signed(64),
            nullable: false,
            values,
        });
    }
    let mut floats = Vec::with_capacity(values.len());
    let mut integers: Vec<Option<BigInt>> = Vec::with_capacity(values.len());
    let (mut saw_float, mut saw_integer, mut saw_boolean) = (false, false, false);
    let (mut saw_negative, mut saw_unsigned) = (false, false);
    for value in values {
        let (float, integer, boolean, float_kind) = match value {
            Kind::Float(number) => (*number, None, false, true),
            Kind::Integer(number) => (
                integer_float(number)?,
                Some((*number).clone()),
                false,
                false,
            ),
            Kind::Boolean(number) => (
                f64::from(u8::from(*number)),
                Some(BigInt::from(u8::from(*number))),
                true,
                false,
            ),
            Kind::Text(text) => match row_text::parse(text) {
                Some(parsed) if parsed.integer_text => {
                    (parsed.value, integer_text(text), false, false)
                }
                Some(parsed) => (parsed.value, None, false, true),
                None => (f64::NAN, None, false, true),
            },
            // Errors='coerce' handles ordinary nonnumeric objects as missing.
            Kind::None | Kind::PandasNa | Kind::Nat => (f64::NAN, None, false, true),
            Kind::Other(value) => {
                return Err(Error::UnimplementedDtype(format!("object scalar {value}")))
            }
        };
        saw_float |= float_kind;
        saw_boolean |= boolean;
        if let Some(integer) = &integer {
            if !boolean {
                saw_integer = true;
                saw_negative |= integer < &BigInt::from(0);
                saw_unsigned |=
                    integer > &BigInt::from(i64::MAX) && integer <= &BigInt::from(u64::MAX);
                saw_float |= integer < &BigInt::from(i64::MIN) || integer > &BigInt::from(u64::MAX);
            }
        } else if !float_kind {
            return Err(Error::FixtureKind);
        }
        floats.push(float);
        integers.push(integer);
        saw_float |= saw_negative && saw_unsigned;
    }
    if saw_float {
        return Ok(Column {
            dtype: Dtype::Float(64),
            nullable: false,
            values: floats
                .into_iter()
                .map(|value| Some(Number::Float(value)))
                .collect(),
        });
    }
    if saw_integer || values.is_empty() {
        let kind = if saw_unsigned {
            Dtype::Unsigned(64)
        } else {
            Dtype::Signed(64)
        };
        let values = integers
            .into_iter()
            .map(|value| {
                let integer = value.ok_or(Error::FixtureKind)?;
                if saw_unsigned {
                    Ok(Some(Number::Unsigned(
                        integer.to_u64().ok_or(Error::FixtureKind)?,
                    )))
                } else {
                    Ok(Some(Number::Signed(
                        integer.to_i64().ok_or(Error::FixtureKind)?,
                    )))
                }
            })
            .collect::<Result<_, Error>>()?;
        return Ok(Column {
            dtype: kind,
            nullable: false,
            values,
        });
    }
    if saw_boolean {
        return Ok(Column {
            dtype: Dtype::Boolean,
            nullable: false,
            values: floats
                .into_iter()
                .map(|value| Some(Number::Boolean(value != 0.0)))
                .collect(),
        });
    }
    Err(Error::FixtureKind)
}
