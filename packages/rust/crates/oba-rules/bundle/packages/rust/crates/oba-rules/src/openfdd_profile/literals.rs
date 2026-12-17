//! Original renderer literal selection and PostgreSQL overload routing.
use super::{
    error::{Error, Result},
    numeric::Numeric,
};
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Kind {
    Integer,
    Bigint,
    Numeric,
}
#[derive(Debug, Clone)]
pub struct Literal {
    pub text: String,
    pub kind: Kind,
}
impl Literal {
    pub fn from_f64(value: f64) -> Result<Self> {
        if !value.is_finite() {
            return Err(Error::new(
                "invalid_number",
                "Finite numerical binary64 input required",
            ));
        }
        let text = if value == 0.0 {
            "0".to_owned()
        } else if value.fract() == 0.0 {
            format!("{value:.0}")
        } else {
            python_nonwhole(value)?
        };
        let kind = if value.fract() == 0.0 && value >= i32::MIN as f64 && value <= i32::MAX as f64 {
            Kind::Integer
        } else if value.fract() == 0.0 && value >= i64::MIN as f64 && value < 9223372036854775808.0
        {
            Kind::Bigint
        } else {
            Kind::Numeric
        };
        Ok(Self { text, kind })
    }
    pub fn numeric(&self) -> Result<Numeric> {
        Numeric::parse(&self.text)
    }
}
pub fn wire(value: f64, result: f64) -> Result<f64> {
    if !result.is_finite() {
        return Err(Error::new(
            "wire_conversion_overflow",
            "SI wire conversion overflow",
        ));
    }
    if result == 0.0 && value != 0.0 {
        return Err(Error::new(
            "wire_conversion_underflow",
            "SI wire conversion underflow",
        ));
    }
    Ok(result)
}
pub fn flow(value: f64) -> Result<f64> {
    wire(value, value * 1000.0)
}
pub fn confirmation(value: f64) -> Result<(f64, Literal)> {
    let minutes = wire(value, value / 60.0)?;
    let effective = wire(minutes, minutes * 60.0)?;
    Ok((minutes, Literal::from_f64(effective)?))
}
fn square(l: &Literal) -> Result<(Kind, Numeric)> {
    let n = l.numeric()?;
    match l.kind {
        Kind::Numeric => Ok((Kind::Numeric, n.mul(&n)?)),
        Kind::Integer | Kind::Bigint => {
            let a = l
                .text
                .parse::<i64>()
                .map_err(|_| Error::new("integer_out_of_range", "Integer constant"))?;
            let squared = (a as i128) * (a as i128);
            let valid = match l.kind {
                Kind::Integer => (i32::MIN as i128..=i32::MAX as i128).contains(&squared),
                _ => (i64::MIN as i128..=i64::MAX as i128).contains(&squared),
            };
            if !valid {
                return Err(Error::new(
                    "integer_out_of_range",
                    "Integer constant arithmetic overflow",
                ));
            }
            Ok((l.kind.clone(), Numeric::integer(squared as i64)))
        }
    }
}
pub fn rss(a: f64, b: f64, fan: Option<f64>) -> Result<f64> {
    let (ka, na) = square(&Literal::from_f64(a)?)?;
    let (kb, nb) = square(&Literal::from_f64(b)?)?;
    let total = na.add(&nb)?;
    if ka == Kind::Numeric || kb == Kind::Numeric {
        let mut value = total.sqrt()?;
        if let Some(f) = fan {
            value = value.add(&Literal::from_f64(f)?.numeric()?)?;
        }
        value.to_f64()
    } else {
        let kind = if ka == Kind::Bigint || kb == Kind::Bigint {
            Kind::Bigint
        } else {
            Kind::Integer
        };
        let limit = if kind == Kind::Integer {
            i32::MAX.to_string()
        } else {
            i64::MAX.to_string()
        };
        if total.coefficient > Numeric::parse(&limit)?.coefficient {
            return Err(Error::new("integer_out_of_range", "Integer sum overflow"));
        }
        let mut value = total.to_f64()?.sqrt();
        if let Some(f) = fan {
            value += Literal::from_f64(f)?.numeric()?.to_f64()?;
        }
        if !value.is_finite() {
            return Err(Error::new(
                "float_overflow",
                "Float parameter addition overflow",
            ));
        }
        Ok(value)
    }
}

/// Python repr uses scientific notation below 1e-4 and two-digit exponent padding.
fn python_nonwhole(value: f64) -> Result<String> {
    let shortest = ryu::Buffer::new().format_finite(value).to_owned();
    let number = Numeric::parse(&shortest)?;
    let digits = number.coefficient().to_string();
    let negative = digits.starts_with('-');
    let digits = digits.trim_start_matches('-');
    let exponent = digits.len() as i32 - number.display_scale() - 1;
    if !(-4..16).contains(&exponent) {
        let mantissa = if digits.len() == 1 {
            digits.to_owned()
        } else {
            format!("{}.{}", &digits[..1], &digits[1..])
        };
        Ok(format!(
            "{}{mantissa}e{}{exponent_abs:02}",
            if negative { "-" } else { "" },
            if exponent < 0 { "-" } else { "+" },
            exponent_abs = exponent.unsigned_abs()
        ))
    } else {
        Ok(number.text())
    }
}
