//! Bounded PostgreSQL17 coefficient/display-scale arithmetic, without database execution.
use super::error::{Error, Result};
use num_bigint::{BigInt, Sign};
use num_integer::Integer;
use num_traits::{One, Signed, ToPrimitive, Zero};
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Numeric {
    pub(crate) coefficient: BigInt,
    pub(crate) scale: i32,
}
fn pow10(n: i32) -> BigInt {
    BigInt::from(10u8).pow(n as u32)
}
fn round_ratio(n: BigInt, d: BigInt) -> BigInt {
    let negative = n.sign() != d.sign();
    let (mut q, r) = n.abs().div_rem(&d.abs());
    if r * 2 >= d.abs() {
        q += 1;
    }
    if negative {
        -q
    } else {
        q
    }
}
impl Numeric {
    pub fn coefficient(&self) -> &BigInt {
        &self.coefficient
    }
    pub fn display_scale(&self) -> i32 {
        self.scale
    }
    pub fn new(coefficient: BigInt, scale: i32) -> Result<Self> {
        if !(0..=16383).contains(&scale) {
            return Err(Error::new("invalid_numeric", "Invalid display scale"));
        }
        if coefficient.bits() > 13606 {
            return Err(Error::new(
                "numeric_profile_limit",
                "Coefficient work bound exceeded",
            ));
        }
        Ok(Self { coefficient, scale })
    }
    pub fn integer(value: i64) -> Self {
        Self {
            coefficient: BigInt::from(value),
            scale: 0,
        }
    }
    pub fn parse(text: &str) -> Result<Self> {
        if text.len() > 20000 || !text.is_ascii() {
            return Err(Error::new(
                "invalid_numeric_text",
                "Finite ASCII decimal required",
            ));
        }
        let (mantissa, exp) = match text.split_once(['e', 'E']) {
            Some((a, b)) => (a, b),
            None => (text, "0"),
        };
        let negative = mantissa.starts_with('-');
        let body = mantissa.strip_prefix(['+', '-']).unwrap_or(mantissa);
        let mut parts = body.split('.');
        let whole = parts.next().unwrap_or("");
        let frac = parts.next().unwrap_or("");
        if parts.next().is_some()
            || whole.is_empty() && frac.is_empty()
            || !whole.bytes().all(|b| b.is_ascii_digit())
            || !frac.bytes().all(|b| b.is_ascii_digit())
        {
            return Err(Error::new(
                "invalid_numeric_text",
                "Invalid decimal mantissa",
            ));
        }
        let ex = exp.strip_prefix(['+', '-']).unwrap_or(exp);
        if ex.len() > 5 {
            return Err(Error::new(
                "numeric_profile_limit",
                "Exponent work bound exceeded",
            ));
        }
        if ex.is_empty() || !ex.bytes().all(|b| b.is_ascii_digit()) {
            return Err(Error::new("invalid_numeric_text", "Invalid exponent"));
        }
        let exponent: i32 = exp
            .parse()
            .map_err(|_| Error::new("invalid_numeric_text", "Invalid exponent"))?;
        let combined = format!("{whole}{frac}");
        let digits = combined.trim_start_matches('0');
        let digits = if digits.is_empty() { "0" } else { digits };
        let scale = frac.len() as i32 - exponent;
        if digits.len() > 4096
            || !(-4096..=16383).contains(&scale)
            || digits.len() + (-scale).max(0) as usize > 4096
        {
            return Err(Error::new(
                "numeric_profile_limit",
                "Decimal work bound exceeded",
            ));
        }
        let mut coefficient = BigInt::parse_bytes(digits.as_bytes(), 10)
            .ok_or_else(|| Error::new("invalid_numeric_text", "Invalid digits"))?;
        if negative {
            coefficient = -coefficient;
        }
        if scale < 0 {
            coefficient *= pow10(-scale);
        }
        Self::new(coefficient, scale.max(0))
    }
    pub fn text(&self) -> String {
        let sign = if self.coefficient.sign() == Sign::Minus {
            "-"
        } else {
            ""
        };
        let mut digits = self.coefficient.abs().to_string();
        if self.scale == 0 {
            return format!("{sign}{digits}");
        }
        let scale = self.scale as usize;
        if digits.len() <= scale {
            digits = format!("{}{}", "0".repeat(scale + 1 - digits.len()), digits);
        }
        let split = digits.len() - scale;
        format!("{sign}{}.{}", &digits[..split], &digits[split..])
    }
    pub fn add(&self, other: &Self) -> Result<Self> {
        let s = self.scale.max(other.scale);
        Self::new(
            &self.coefficient * pow10(s - self.scale) + &other.coefficient * pow10(s - other.scale),
            s,
        )
    }
    pub fn sub(&self, other: &Self) -> Result<Self> {
        self.add(&Self {
            coefficient: -&other.coefficient,
            scale: other.scale,
        })
    }
    pub fn mul(&self, other: &Self) -> Result<Self> {
        Self::new(
            &self.coefficient * &other.coefficient,
            self.scale + other.scale,
        )
    }
    fn weight_first(&self) -> (i32, BigInt) {
        if self.coefficient.is_zero() {
            return (0, BigInt::zero());
        }
        let weight =
            (self.coefficient.abs().to_string().len() as i32 - self.scale - 1).div_euclid(4);
        let shift = -self.scale - 4 * weight;
        let first = if shift >= 0 {
            self.coefficient.abs() * pow10(shift)
        } else {
            self.coefficient.abs() / pow10(-shift)
        };
        (weight, first)
    }
    pub fn division_scale(&self, other: &Self) -> i32 {
        let (w, f) = self.weight_first();
        let (ow, of) = other.weight_first();
        let qw = w - ow - i32::from(f <= of);
        (16 - 4 * qw)
            .max(self.scale)
            .max(other.scale)
            .clamp(0, 1000)
    }
    pub fn div(&self, other: &Self) -> Result<Self> {
        if other.coefficient.is_zero() {
            return Err(Error::new("division_by_zero", "NUMERIC division by zero"));
        }
        let scale = self.division_scale(other);
        let shift = scale + other.scale - self.scale;
        let mut n = self.coefficient.clone();
        let mut d = other.coefficient.clone();
        if shift >= 0 {
            n *= pow10(shift);
        } else {
            d *= pow10(-shift);
        }
        Self::new(round_ratio(n, d), scale)
    }
    pub fn round(&self, scale: i32) -> Result<Self> {
        if !(-16383..=16383).contains(&scale) {
            return Err(Error::new("invalid_scale", "Unsupported rounding scale"));
        }
        if scale >= self.scale {
            return Self::new(&self.coefficient * pow10(scale - self.scale), scale);
        }
        let c = round_ratio(self.coefficient.clone(), pow10(self.scale - scale));
        if scale >= 0 {
            Self::new(c, scale)
        } else {
            Self::new(c * pow10(-scale), 0)
        }
    }
    pub fn sqrt(&self) -> Result<Self> {
        if self.coefficient.is_negative() {
            return Err(Error::new(
                "numeric_sqrt_negative",
                "Negative NUMERIC square root",
            ));
        }
        let (w, _) = self.weight_first();
        let scale = (16 - (2 * w + 1)).max(self.scale).clamp(0, 1000);
        let shift = 2 * scale - self.scale;
        let (n, d) = if shift >= 0 {
            (&self.coefficient * pow10(shift), BigInt::one())
        } else {
            (self.coefficient.clone(), pow10(-shift))
        };
        let mut c = (&n / &d).sqrt();
        if &n * 4 >= d * (&c * 2u8 + BigInt::one()).pow(2) {
            c += 1;
        }
        Self::new(c, scale)
    }
    pub fn to_f64(&self) -> Result<f64> {
        let v = self
            .text()
            .parse::<f64>()
            .map_err(|_| Error::new("float_overflow", "NUMERIC to float8"))?;
        if !v.is_finite() {
            return Err(Error::new("float_overflow", "NUMERIC to float8"));
        }
        if v == 0.0 && !self.coefficient.is_zero() {
            return Err(Error::new("float_underflow", "NUMERIC to float8"));
        }
        Ok(v)
    }
    pub fn reached(&self, ticks: i128) -> bool {
        BigInt::from(ticks) * pow10(self.scale) >= &self.coefficient * 1_000_000
    }
}
/// One correctly rounded rational-to-binary64 operation, avoiding double rounding operands.
pub fn ratio_f64(n: BigInt, d: BigInt) -> Result<f64> {
    if n.bits() > 13606 || d.bits() > 13606 {
        return Err(Error::new(
            "numeric_profile_limit",
            "Exact ratio work bound exceeded",
        ));
    }
    if d.is_zero() {
        return Err(Error::new(
            "division_by_zero",
            "Exact ratio denominator zero",
        ));
    }
    if n.is_zero() {
        return Ok(0.0);
    }
    let negative = n.sign() != d.sign();
    let n = n.abs();
    let d = d.abs();
    let mut exponent = n.bits() as i32 - d.bits() as i32;
    let below = if exponent >= 0 {
        n < (&d << exponent as usize)
    } else {
        (&n << (-exponent) as usize) < d
    };
    if below {
        exponent -= 1;
    }
    if exponent > 1023 {
        return Err(Error::new("float_overflow", "Exact ratio exceeds binary64"));
    }
    let shift = if exponent < -1022 {
        1074
    } else {
        52 - exponent
    };
    let (a, b) = if shift >= 0 {
        (n << shift as usize, d)
    } else {
        (n, d << (-shift) as usize)
    };
    let (mut q, r) = a.div_rem(&b);
    let twice = &r * 2;
    if twice > b || twice == b && q.is_odd() {
        q += 1;
    }
    let q = q
        .to_u64()
        .ok_or_else(|| Error::new("float_overflow", "Exact ratio significand"))?;
    let mut bits = if exponent < -1022 {
        q
    } else {
        let mut e = exponent;
        let mut sig = q;
        if sig == 1u64 << 53 {
            sig >>= 1;
            e += 1;
        }
        if e > 1023 {
            return Err(Error::new("float_overflow", "Exact ratio rounded overflow"));
        }
        (((e + 1023) as u64) << 52) | (sig - (1u64 << 52))
    };
    if negative {
        bits |= 1u64 << 63;
    }
    Ok(f64::from_bits(bits))
}
pub fn seconds(ticks: i128) -> Result<f64> {
    ratio_f64(BigInt::from(ticks), BigInt::from(1_000_000))
}
