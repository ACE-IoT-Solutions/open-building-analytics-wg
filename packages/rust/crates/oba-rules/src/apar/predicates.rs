//! Handwritten NIST APAR comparisons. The registry supplies names, never execution.

use super::math::{add, divide, sub, MathError, MathResult};
use std::{borrow::Borrow, collections::BTreeMap};

pub(super) trait OperandValues {
    fn lookup(&self, name: &str) -> Option<f64>;
}

impl<K: Ord + Borrow<str>> OperandValues for BTreeMap<K, f64> {
    fn lookup(&self, name: &str) -> Option<f64> {
        self.get(name).copied()
    }
}

impl OperandValues for &[(&str, f64)] {
    fn lookup(&self, name: &str) -> Option<f64> {
        self.iter()
            .find(|(symbol, _)| *symbol == name)
            .map(|(_, value)| *value)
    }
}

pub(super) struct Operands<T: OperandValues>(pub T);

impl<T: OperandValues> Operands<T> {
    fn get(&self, name: &str) -> MathResult<f64> {
        self.0
            .lookup(name)
            .ok_or_else(|| MathError::Missing(name.to_owned()))
    }
}

pub(super) fn eligible(rule: u8, operands: &Operands<impl OperandValues>) -> MathResult<bool> {
    if rule != 2 && rule != 18 {
        return Ok(true);
    }
    let r = operands.get("R")?;
    let o = operands.get("O")?;
    let separation = sub(r, o)?.abs();
    if separation < operands.get("deltaMin")? {
        return Ok(false);
    }
    Ok(sub(o, r)? != 0.0)
}

pub(super) fn evaluate(rule: u8, operands: &Operands<impl OperandValues>) -> MathResult<bool> {
    let v = |name| operands.get(name);
    Ok(match rule {
        1 => v("S")? < sub(add(v("M")?, v("fs")?)?, v("et")?)?,
        2 | 18 => {
            let fraction = divide(sub(v("M")?, v("R")?)?, sub(v("O")?, v("R")?)?)?;
            sub(fraction, v("fmin")?)?.abs() > v("ef")?
        }
        3 => {
            let full_heating = sub(v("h")?, 1.0)?.abs() <= v("eh")?;
            full_heating && sub(v("SP")?, v("S")?)? >= v("et")?
        }
        4 => sub(v("h")?, 1.0)?.abs() <= v("eh")?,
        5 => v("O")? > add(sub(v("SP")?, v("fs")?)?, v("et")?)?,
        6 | 12 | 17 => v("S")? > add(sub(v("R")?, v("fr")?)?, v("et")?)?,
        7 => sub(sub(v("S")?, v("fs")?)?, v("M")?)?.abs() > v("et")?,
        8 => v("O")? < sub(sub(v("SP")?, v("fs")?)?, v("et")?)?,
        9 => v("O")? > add(v("co")?, v("et")?)?,
        10 => sub(v("O")?, v("M")?)?.abs() > v("et")?,
        11 | 16 => v("S")? > add(add(v("M")?, v("fs")?)?, v("et")?)?,
        13 | 19 => {
            let full_cooling = sub(v("c")?, 1.0)?.abs() <= v("ec")?;
            full_cooling && sub(v("S")?, v("SP")?)? >= v("et")?
        }
        14 | 20 => sub(v("c")?, 1.0)?.abs() <= v("ec")?,
        15 => v("O")? < sub(v("co")?, v("et")?)?,
        21 => {
            v("c")? > v("ec")?
                && v("h")? > v("eh")?
                && v("d")? > v("ed")?
                && v("d")? < sub(1.0, v("ed")?)?
        }
        22 => v("h")? > v("eh")? && v("c")? > v("ec")?,
        23 => v("h")? > v("eh")? && v("d")? > v("ed")?,
        24 => v("d")? > v("ed")? && v("d")? < sub(1.0, v("ed")?)? && v("c")? > v("ec")?,
        25 => sub(v("S")?, v("SP")?)?.abs() > v("et")?,
        26 => v("M")? < sub(v("R")?.min(v("O")?), v("et")?)?,
        27 => v("M")? > add(v("R")?.max(v("O")?), v("et")?)?,
        28 => v("transitionsPerHour")? > v("maximumTransitionsPerHour")?,
        _ => return Err(MathError::UnknownRule),
    })
}
