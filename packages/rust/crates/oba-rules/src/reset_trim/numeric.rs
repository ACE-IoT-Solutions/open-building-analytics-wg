//! Decimal display arithmetic derived independently from the pinned PG numeric source.
use num_bigint::BigInt;
use num_traits::{Signed, ToPrimitive, Zero};

#[derive(Clone, Debug)]
pub struct Decimal {
    pub units: BigInt,
    pub scale: u32,
}
fn ten(n: u32) -> BigInt {
    BigInt::from(10).pow(n)
}
impl Decimal {
    pub fn parse(text: &str) -> Self {
        let (mantissa, exponent) = text
            .split_once(['e', 'E'])
            .map_or((text, 0), |(m, e)| (m, e.parse::<i32>().unwrap()));
        let fractional = mantissa.split_once('.').map_or(0, |(_, f)| f.len() as i32);
        let digits = mantissa.replace('.', "");
        let mut units = digits.parse::<BigInt>().unwrap();
        let scale = fractional - exponent;
        if scale < 0 {
            units *= ten((-scale) as u32);
        }
        Self {
            units,
            scale: scale.max(0) as u32,
        }
    }
    pub fn micros(value: i128, scale: u32) -> Self {
        assert!(scale == 1 || scale == 6);
        Self {
            units: BigInt::from(if scale == 1 { value / 100_000 } else { value }),
            scale,
        }
    }
    pub fn add(&mut self, rhs: &Self) {
        // Equal decimal scales already share the same exact integer unit.
        // Avoid constructing powers of ten and multiplying both operands by one.
        if self.scale == rhs.scale {
            self.units += &rhs.units;
            return;
        }
        let scale = self.scale.max(rhs.scale);
        self.units = &self.units * ten(scale - self.scale) + &rhs.units * ten(scale - rhs.scale);
        self.scale = scale;
    }
    pub fn mul(&self, rhs: &Self) -> Self {
        Self {
            units: &self.units * &rhs.units,
            scale: self.scale + rhs.scale,
        }
    }
    fn head(&self) -> (i32, u32) {
        if self.units.is_zero() {
            return (0, 0);
        }
        let digits = self.units.abs().to_string();
        let leading_power = digits.len() as i32 - 1 - self.scale as i32;
        let weight = leading_power.div_euclid(4);
        let shift = self.scale as i32 + 4 * weight;
        let first = if shift >= 0 {
            self.units.abs() / ten(shift as u32)
        } else {
            self.units.abs() * ten((-shift) as u32)
        };
        (weight, first.to_u32().unwrap())
    }
    pub fn div(&self, rhs: &Self) -> Self {
        assert!(!rhs.units.is_zero());
        let (nw, nf) = self.head();
        let (dw, df) = rhs.head();
        let qweight = nw - dw - i32::from(nf <= df);
        let scale = (16 - 4 * qweight)
            .max(self.scale as i32)
            .max(rhs.scale as i32)
            .clamp(0, 1000) as u32;
        let numerator = self.units.abs() * ten(rhs.scale + scale);
        let denominator = rhs.units.abs() * ten(self.scale);
        let mut units = &numerator / &denominator;
        if (&numerator % &denominator) * 2 >= denominator {
            units += 1;
        }
        if self.units.sign() != rhs.units.sign() {
            units = -units;
        }
        Self { units, scale }
    }
    pub fn text(&self) -> String {
        let negative = self.units.is_negative();
        let mut digits = self.units.abs().to_string();
        let scale = self.scale as usize;
        if digits.len() <= scale {
            digits = format!("{}{}", "0".repeat(scale + 1 - digits.len()), digits);
        }
        if scale > 0 {
            digits.insert(digits.len() - scale, '.');
        }
        if negative {
            digits.insert(0, '-');
        }
        digits
    }
    pub fn le_micros(&self, micros: i128) -> bool {
        // Cancel the same strictly positive decimal factor on both sides.
        // This preserves integer comparison for all signs without rounding.
        match self.scale.cmp(&6) {
            std::cmp::Ordering::Less => &self.units * ten(6 - self.scale) <= BigInt::from(micros),
            std::cmp::Ordering::Equal => self.units <= BigInt::from(micros),
            std::cmp::Ordering::Greater => self.units <= BigInt::from(micros) * ten(self.scale - 6),
        }
    }
}
pub fn rendered_float(value: f64) -> String {
    if value.fract() == 0.0 {
        format!("{value:.0}")
    } else {
        ryu::Buffer::new().format_finite(value).to_owned()
    }
}
#[cfg(test)]
pub fn exact_seconds(micros: i128) -> serde_json::Value {
    // Render the same exact six decimal places directly from integer units.
    // unsigned_abs also represents i128::MIN without signed negation overflow.
    let magnitude = micros.unsigned_abs();
    let text = format!(
        "{}{}.{:06}",
        if micros < 0 { "-" } else { "" },
        magnitude / 1_000_000,
        magnitude % 1_000_000
    );
    serde_json::from_str(&text).unwrap()
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn cancelled_microsecond_comparison_matches_original_integer_expression() {
        let units = [
            "0",
            "1",
            "-1",
            "999999",
            "-999999",
            "1000000",
            "-1000000",
            "999999999999999999999999999999999999999999999999999999999999999999",
            "-999999999999999999999999999999999999999999999999999999999999999999",
        ];
        let micros = [
            i128::MIN,
            i128::MIN + 1,
            -1_000_001,
            -1_000_000,
            -999_999,
            -1,
            0,
            1,
            999_999,
            1_000_000,
            1_000_001,
            i128::MAX - 1,
            i128::MAX,
        ];
        for unit in units {
            for scale in [0, 1, 5, 6, 7, 19, 1000] {
                let decimal = Decimal {
                    units: unit.parse().unwrap(),
                    scale,
                };
                for value in micros {
                    let old = &decimal.units * ten(6) <= BigInt::from(value) * ten(scale);
                    assert_eq!(
                        decimal.le_micros(value),
                        old,
                        "{unit} scale={scale} micros={value}"
                    );
                }
            }
        }
    }
    #[test]
    fn integer_seconds_rendering_matches_original_decimal_lexemes() {
        let mut values = vec![
            i128::MIN,
            i128::MIN + 1,
            i128::MAX,
            i128::MAX - 1,
            -1_000_001,
            -1_000_000,
            -999_999,
            -1,
            0,
            1,
            999_999,
            1_000_000,
            1_000_001,
        ];
        let mut state = 0x123456789abcdefu128;
        for _ in 0..1024 {
            state = state.wrapping_mul(6364136223846793005).wrapping_add(1);
            values.push(state as i128);
        }
        for micros in values {
            let old_text = Decimal::micros(micros, 6).text();
            let old_value: serde_json::Value = serde_json::from_str(&old_text).unwrap();
            let actual = exact_seconds(micros);
            assert_eq!(actual, old_value, "{micros}");
            assert_eq!(actual.to_string(), old_text, "{micros}");
        }
    }
    #[test]
    fn addition_matches_original_scale_alignment() {
        let operands = [
            "0",
            "0.0",
            "-0.000000",
            "1",
            "-1",
            "1.000001",
            "-1.000001",
            "999999999999999999999999999999999999999999999999.000001",
            "-999999999999999999999999999999999999999999999999.000001",
            "1e-1000",
            "-1e-1000",
            "1e1000",
            "-1e1000",
        ];
        for left in operands {
            for right in operands {
                let mut actual = Decimal::parse(left);
                let rhs = Decimal::parse(right);
                let scale = actual.scale.max(rhs.scale);
                let expected =
                    &actual.units * ten(scale - actual.scale) + &rhs.units * ten(scale - rhs.scale);
                actual.add(&rhs);
                assert_eq!(actual.units, expected, "{left} + {right}");
                assert_eq!(actual.scale, scale, "{left} + {right}");
            }
        }
    }
    #[test]
    fn source_display_arithmetic() {
        assert_eq!(
            Decimal::parse("1").div(&Decimal::parse("8")).text(),
            "0.12500000000000000000"
        );
        assert_eq!(
            Decimal::parse("0.0").div(&Decimal::parse("3600.0")).text(),
            "0.00000000000000000000"
        );
        assert_eq!(
            Decimal::parse("100.0")
                .mul(&Decimal::parse("3600.000000"))
                .div(&Decimal::parse("3600.000000"))
                .text(),
            "100.0000000000000000"
        );
        let mut sum = Decimal::parse("0.0");
        sum.add(&Decimal::parse("1.000001"));
        assert_eq!(sum.text(), "1.000001");
    }
}
