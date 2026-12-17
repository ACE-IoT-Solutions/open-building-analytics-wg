//! Strict containers/kinds, depth96 and decoded duplicate rejection.
use super::{Error, Result};
use serde::{
    de::{Error as _, MapAccess, SeqAccess, Visitor},
    Deserializer,
};
use serde_json::{value::RawValue, Value};
use std::collections::HashSet;
fn invalid() -> Error {
    Error::new("strict_json", "", "Request must be strict JSON.")
}
fn project(raw: &RawValue) -> std::result::Result<Value, serde_json::Error> {
    match raw.get().as_bytes()[0] {
        b'{' => serde_json::Deserializer::from_str(raw.get()).deserialize_map(Containers),
        b'[' => serde_json::Deserializer::from_str(raw.get()).deserialize_seq(Containers),
        // The ordinary integer visitor erases lexical -0. Decode its IEEE
        // value explicitly; the caller's original byte slice is never rewritten.
        _ if raw.get() == "-0" => Ok(serde_json::json!(-0.0f64)),
        _ => serde_json::from_str(raw.get()),
    }
}
struct Containers;
impl<'de> Visitor<'de> for Containers {
    type Value = Value;
    fn expecting(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.write_str("JSON container")
    }
    fn visit_map<M: MapAccess<'de>>(self, mut map: M) -> std::result::Result<Value, M::Error> {
        let mut seen = HashSet::new();
        let mut object = serde_json::Map::new();
        while let Some((key, raw)) = map.next_entry::<String, &RawValue>()? {
            if !seen.insert(key.clone()) {
                return Err(M::Error::custom("Duplicate decoded key"));
            }
            object.insert(key, project(raw).map_err(M::Error::custom)?);
        }
        Ok(Value::Object(object))
    }
    fn visit_seq<S: SeqAccess<'de>>(self, mut sequence: S) -> std::result::Result<Value, S::Error> {
        let mut array = Vec::new();
        while let Some(raw) = sequence.next_element::<&RawValue>()? {
            array.push(project(raw).map_err(S::Error::custom)?);
        }
        Ok(Value::Array(array))
    }
}
pub(super) fn parse(raw: &[u8]) -> Result<Value> {
    let text = std::str::from_utf8(raw).map_err(|_| invalid())?;
    let (mut quoted, mut escaped, mut depth) = (false, false, 0usize);
    for byte in text.bytes() {
        if quoted {
            if escaped {
                escaped = false;
            } else if byte == b'\\' {
                escaped = true;
            } else if byte == b'"' {
                quoted = false;
            }
        } else if byte == b'"' {
            quoted = true;
        } else if matches!(byte, b'{' | b'[') {
            depth += 1;
            if depth > 96 {
                return Err(invalid());
            }
        } else if matches!(byte, b'}' | b']') {
            depth = depth.saturating_sub(1);
        }
    }
    let borrowed: &RawValue = serde_json::from_str(text).map_err(|_| invalid())?;
    project(borrowed).map_err(|_| invalid())
}
pub(super) fn closed<'a>(
    value: &'a Value,
    names: &[&str],
    code: &'static str,
    path: &str,
) -> Result<&'a serde_json::Map<String, Value>> {
    value
        .as_object()
        .filter(|v| v.len() == names.len() && names.iter().all(|name| v.contains_key(*name)))
        .ok_or_else(|| Error::new(code, path, "Expected exact closed object fields."))
}
