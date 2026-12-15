//! Preserve ordinary JSON container kinds with arbitrary-precision scalar numbers.
//!
//! `Value`'s arbitrary-precision deserializer recognizes a private number map. Ordinary
//! caller objects must never enter that deserializer: only scalar lexemes do.
use serde::{
    de::{Error, MapAccess, SeqAccess, Visitor},
    Deserializer,
};
use serde_json::{value::RawValue, Map, Value};
use std::fmt;

/// Decode lexical JSON, preserving numbers, object keys and last duplicate values.
/// Container nesting retains the ordinary serde JSON Value recursion budget of 128.
pub fn from_str(text: &str) -> Result<Value, serde_json::Error> {
    let raw: &RawValue = serde_json::from_str(text)?;
    project(raw, 0)
}

/// Decode UTF-8 JSON bytes with the same kind-preserving policy as [`from_str`].
pub fn from_slice(bytes: &[u8]) -> Result<Value, serde_json::Error> {
    let raw: &RawValue = serde_json::from_slice(bytes)?;
    project(raw, 0)
}

fn project(raw: &RawValue, depth: usize) -> Result<Value, serde_json::Error> {
    let object = match raw.get().as_bytes()[0] {
        b'{' => true,
        b'[' => false,
        // Scalars alone reach Value's arbitrary-precision number deserializer.
        _ => return serde_json::from_str(raw.get()),
    };
    if depth >= 127 {
        return Err(serde_json::Error::custom("recursion limit exceeded"));
    }
    let mut decoder = serde_json::Deserializer::from_str(raw.get());
    let visitor = Container { depth: depth + 1 };
    if object {
        decoder.deserialize_map(visitor)
    } else {
        decoder.deserialize_seq(visitor)
    }
}

struct Container {
    depth: usize,
}
impl<'de> Visitor<'de> for Container {
    type Value = Value;

    fn expecting(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        formatter.write_str("JSON container")
    }

    fn visit_map<M: MapAccess<'de>>(self, mut input: M) -> Result<Value, M::Error> {
        let mut object = Map::new();
        while let Some((key, raw)) = input.next_entry::<String, &'de RawValue>()? {
            object.insert(key, project(raw, self.depth).map_err(M::Error::custom)?);
        }
        Ok(Value::Object(object))
    }

    fn visit_seq<S: SeqAccess<'de>>(self, mut input: S) -> Result<Value, S::Error> {
        let mut array = Vec::new();
        while let Some(raw) = input.next_element::<&'de RawValue>()? {
            array.push(project(raw, self.depth).map_err(S::Error::custom)?);
        }
        Ok(Value::Array(array))
    }
}

#[cfg(test)]
mod tests;
