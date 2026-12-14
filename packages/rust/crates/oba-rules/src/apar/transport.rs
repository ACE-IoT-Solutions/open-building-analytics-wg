//! Explicit APAR CSV/UTC transport, separate from the Source microsecond codec.
use super::{AparError, AparInput};
use serde_json::Value;
use std::collections::BTreeMap;

/// Parse UTC RFC3339 observations with at most nine fractional digits.
///
/// Calendar text must use ASCII, T and Z or +00:00. Unknown offsets and leap
/// seconds are refused. Exact nanosecond order and cadence classification are
/// checked before projecting to the reviewed binary64-seconds numerical API.
pub fn from_utc_tokens(
    tokens: &[String],
    columns: BTreeMap<String, Vec<Value>>,
) -> Result<AparInput, AparError> {
    let mut ticks = Vec::with_capacity(tokens.len());
    for (row, text) in tokens.iter().enumerate() {
        let fail = || {
            AparError::new(
                "invalid_timestamp",
                &format!("/rows/{row}/timestamp"),
                "Require unambiguous ASCII UTC RFC3339 with nanosecond precision",
            )
        };
        if !text.is_ascii() || text.len() < 20 || text.as_bytes()[10] != b'T' {
            return Err(fail());
        }
        let suffix = if text.ends_with('Z') {
            1
        } else if text.ends_with("+00:00") {
            6
        } else {
            return Err(fail());
        };
        let end = text.len() - suffix;
        if end < 19 {
            return Err(fail());
        }
        let fraction = &text[19..end];
        if !fraction.is_empty()
            && (!fraction.starts_with('.')
                || fraction.len() < 2
                || fraction.len() > 10
                || !fraction[1..].bytes().all(|b| b.is_ascii_digit()))
        {
            return Err(fail());
        }
        let parsed = chrono::DateTime::parse_from_rfc3339(text).map_err(|_| fail())?;
        if parsed.timestamp_subsec_nanos() >= 1_000_000_000 {
            return Err(fail());
        }
        ticks.push(Some(
            i128::from(parsed.timestamp()) * 1_000_000_000
                + i128::from(parsed.timestamp_subsec_nanos()),
        ));
        // Check each prefix to preserve the earliest original row's refusal.
        AparInput::from_utc_nanoseconds(&ticks[ticks.len().saturating_sub(2)..], BTreeMap::new())
            .map_err(|mut error| {
            error.path = format!("/rows/{row}/timestamp");
            error
        })?;
    }
    AparInput::from_utc_nanoseconds(&ticks, columns)
}

/// Parse an ASCII decimal CSV cell. Invalid/nonfinite numeric evidence is null.
/// Reserved equipment labels must bypass this function and retain exact text.
pub fn scalar(text: &str) -> Value {
    let text = text.trim_matches(|c: char| c.is_ascii_whitespace());
    let bytes = text.as_bytes();
    let mut pos = usize::from(matches!(bytes.first(), Some(b'+' | b'-')));
    let mut digits = 0;
    while bytes.get(pos).is_some_and(u8::is_ascii_digit) {
        pos += 1;
        digits += 1;
    }
    if bytes.get(pos) == Some(&b'.') {
        pos += 1;
        while bytes.get(pos).is_some_and(u8::is_ascii_digit) {
            pos += 1;
            digits += 1;
        }
    }
    if digits == 0 {
        return Value::Null;
    }
    if matches!(bytes.get(pos), Some(b'e' | b'E')) {
        pos += 1;
        if matches!(bytes.get(pos), Some(b'+' | b'-')) {
            pos += 1;
        }
        let start = pos;
        while bytes.get(pos).is_some_and(u8::is_ascii_digit) {
            pos += 1;
        }
        if start == pos {
            return Value::Null;
        }
    }
    if pos != bytes.len() {
        return Value::Null;
    }
    text.parse::<f64>()
        .ok()
        .filter(|v| v.is_finite())
        .map(Value::from)
        .unwrap_or(Value::Null)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn clock_text_does_not_truncate_or_infer_offsets() {
        let run = |a: &str, b: &str| from_utc_tokens(&[a.into(), b.into()], BTreeMap::new());
        assert!(run("2026-01-01T00:00:00Z", "2026-01-01T00:01:00+00:00").is_ok());
        let error = run("2026-01-01T00:00:00Z", "2026-01-01T00:01:00.0000001Z").unwrap_err();
        assert_eq!(error.path, "/rows/1/timestamp");
        let input = run(
            "1969-12-31T23:59:59.999999999Z",
            "1970-01-01T00:00:59.999999999Z",
        )
        .unwrap();
        assert_eq!(
            input.timestamps[0].as_f64().unwrap().to_bits(),
            (-1e-9_f64).to_bits()
        );
        for invalid in [
            "2026-01-01T00:00:00-00:00",
            "2026-01-01 00:00:00Z",
            "2026-01-01T01:00:00+01:00",
            "2026-01-01T00:00:00.0000000001Z",
            "2016-12-31T23:59:60Z",
        ] {
            assert!(
                from_utc_tokens(&[invalid.into()], BTreeMap::new()).is_err(),
                "{invalid}"
            );
        }
    }
    #[test]
    fn ascii_numeric_transport_is_explicit() {
        for text in [
            "true", "NaN", "Infinity", "0x10", "1_000", "１", "1e", ".", "\u{a0}1",
        ] {
            assert_eq!(scalar(text), Value::Null, "{text}");
        }
        for (text, value) in [
            (" +1e2 ", 100.0_f64),
            (".5", 0.5),
            ("1.", 1.0),
            ("-0", -0.0),
        ] {
            assert_eq!(scalar(text).as_f64().unwrap().to_bits(), value.to_bits());
        }
    }
}
