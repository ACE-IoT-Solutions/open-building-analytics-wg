//! Private NumPy-style numeric promotion and operation stages.
//! No universal f64 conversion: narrow integers wrap and float32 stays float32.
use super::numeric::{Column, Dtype, Number};

#[derive(Debug, PartialEq, Eq)]
pub(super) enum Error {
    BooleanSubtraction,
    Length,
    InvalidStorage,
}

fn promote(left: &Dtype, right: &Dtype) -> Dtype {
    use Dtype::{Boolean, Float, Signed, Unsigned};
    match (left, right) {
        (Boolean, other) | (other, Boolean) => other.clone(),
        (Float(64), _) | (_, Float(64)) => Float(64),
        (Float(32), Signed(32 | 64) | Unsigned(32 | 64))
        | (Signed(32 | 64) | Unsigned(32 | 64), Float(32)) => Float(64),
        (Float(_), _) | (_, Float(_)) => Float(32),
        (Signed(a), Signed(b)) => Signed(*a.max(b)),
        (Unsigned(a), Unsigned(b)) => Unsigned(*a.max(b)),
        (Signed(signed), Unsigned(unsigned)) | (Unsigned(unsigned), Signed(signed)) => {
            if signed > unsigned {
                Signed(*signed)
            } else if *unsigned < 64 {
                Signed(unsigned * 2)
            } else {
                Float(64)
            }
        }
    }
}

pub(super) fn as_float(value: &Number) -> f64 {
    match value {
        Number::Boolean(value) => f64::from(u8::from(*value)),
        Number::Signed(value) => *value as f64,
        Number::Unsigned(value) => *value as f64,
        Number::Float(value) => *value,
    }
}

fn integer(value: &Number) -> Result<i128, Error> {
    match value {
        Number::Boolean(value) => Ok(i128::from(*value)),
        Number::Signed(value) => Ok(i128::from(*value)),
        Number::Unsigned(value) => Ok(i128::from(*value)),
        Number::Float(_) => Err(Error::InvalidStorage),
    }
}

fn difference(left: &Number, right: &Number, kind: &Dtype) -> Result<Number, Error> {
    match kind {
        Dtype::Boolean => Err(Error::BooleanSubtraction),
        Dtype::Float(32) => Ok(Number::Float(f64::from(
            as_float(left) as f32 - as_float(right) as f32,
        ))),
        Dtype::Float(_) => Ok(Number::Float(as_float(left) - as_float(right))),
        Dtype::Signed(bits) => {
            let modulus = 1i128 << bits;
            let mut result = (integer(left)? - integer(right)?).rem_euclid(modulus);
            if result >= modulus / 2 {
                result -= modulus;
            }
            Ok(Number::Signed(result as i64))
        }
        Dtype::Unsigned(bits) => {
            let result = (integer(left)? - integer(right)?).rem_euclid(1i128 << bits);
            Ok(Number::Unsigned(result as u64))
        }
    }
}

pub(super) fn subtract(left: &Column, right: &Column) -> Result<Column, Error> {
    if left.values.len() != right.values.len() {
        return Err(Error::Length);
    }
    let kind = promote(&left.dtype, &right.dtype);
    // The dtype error precedes element iteration, including empty arrays.
    if kind == Dtype::Boolean {
        return Err(Error::BooleanSubtraction);
    }
    let values = left
        .values
        .iter()
        .zip(&right.values)
        .map(|(left, right)| match (left, right) {
            (Some(left), Some(right)) => difference(left, right, &kind).map(Some),
            _ => Ok(None),
        })
        .collect::<Result<Vec<_>, _>>()?;
    Ok(Column {
        dtype: kind,
        nullable: left.nullable || right.nullable,
        values,
    })
}

/// The rule parameter helper returns a weak Python float, not a NumPy f64 scalar.
/// Float32 arrays therefore cast that scalar to f32 BEFORE their operation.
pub(super) fn with_float(column: &Column, value: f64, add: bool) -> Column {
    let kind = if column.dtype == Dtype::Float(32) {
        Dtype::Float(32)
    } else {
        Dtype::Float(64)
    };
    let values = column
        .values
        .iter()
        .map(|item| {
            item.as_ref().map(|item| {
                let left = as_float(item);
                let result = if kind == Dtype::Float(32) {
                    let (left, right) = (left as f32, value as f32);
                    f64::from(if add { left + right } else { left - right })
                } else if add {
                    left + value
                } else {
                    left - value
                };
                Number::Float(result)
            })
        })
        .collect();
    Column {
        dtype: kind,
        nullable: column.nullable,
        values,
    }
}

pub(super) fn compare_float(column: &Column, value: f64, greater: bool) -> Vec<Option<bool>> {
    let right = if column.dtype == Dtype::Float(32) {
        f64::from(value as f32)
    } else {
        value
    };
    column
        .values
        .iter()
        .map(|item| {
            item.as_ref().map(|item| {
                let left = as_float(item);
                if greater {
                    left > right
                } else {
                    left < right
                }
            })
        })
        .collect()
}
