//! Exact complete-result duration storage; JSON formatting occurs at serialization.
use serde::{Serialize, Serializer};
use serde_json::value::RawValue;

/// Every row retains its freshly calculated integer duration, without binary64 conversion.
#[derive(Clone)]
pub(super) struct ExactSeconds(pub i128);

impl Serialize for ExactSeconds {
    fn serialize<S: Serializer>(&self, serializer: S) -> Result<S::Ok, S::Error> {
        // Identical fixed-six number lexeme to numeric::exact_seconds, including i128::MIN.
        let magnitude = self.0.unsigned_abs();
        let text = format!(
            "{}{}.{:06}",
            if self.0 < 0 { "-" } else { "" },
            magnitude / 1_000_000,
            magnitude % 1_000_000
        );
        let raw = RawValue::from_string(text).map_err(serde::ser::Error::custom)?;
        raw.serialize(serializer)
    }
}

#[cfg(test)]
mod tests {
    use super::ExactSeconds;
    use crate::reset_trim::numeric;

    #[test]
    fn exact_duration_storage_preserves_old_value_and_raw_lexeme() {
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
        // Clock-bounded intervals, hour-gap boundary and full calendar-span streaks.
        for value in [
            3_599_999_999,
            3_600_000_000,
            3_600_000_001,
            315_537_897_599_999_999,
        ] {
            values.extend([value, -value]);
        }
        for micros in values {
            let old = numeric::exact_seconds(micros);
            let duration = ExactSeconds(micros);
            assert_eq!(
                serde_json::to_string(&duration).unwrap(),
                old.to_string(),
                "{micros}"
            );
            let value = serde_json::to_value(&duration).unwrap();
            assert_eq!(value, old, "{micros}");
            assert_eq!(value.to_string(), old.to_string(), "{micros}");
        }
    }
}
