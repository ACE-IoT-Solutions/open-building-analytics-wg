//! APAR JS transport: preserve map kinds while retaining serde-wasm-bindgen primitives.
//!
//! This visitor consumes the existing JS deserializer rather than serializing JS to JSON.
//! Literal user map keys never enter serde_json's private arbitrary-precision map decoder.
use serde::{
    de::{DeserializeSeed, MapAccess, SeqAccess, Visitor},
    Deserializer,
};
use serde_json::{Map, Number, Value};
use std::{collections::BTreeMap, fmt};
use wasm_bindgen::JsValue;

pub(crate) fn value(input: JsValue) -> Result<Value, serde_wasm_bindgen::Error> {
    ValueSeed.deserialize(serde_wasm_bindgen::Deserializer::from(input))
}

pub(crate) fn parameters(
    input: JsValue,
) -> Result<BTreeMap<String, Value>, serde_wasm_bindgen::Error> {
    // Preserve the prior BTreeMap transport's map/iterable behavior at the top level.
    let map = serde_wasm_bindgen::Deserializer::from(input).deserialize_map(ObjectVisitor)?;
    Ok(map.into_iter().collect())
}

struct ValueSeed;
impl<'de> DeserializeSeed<'de> for ValueSeed {
    type Value = Value;

    fn deserialize<D: Deserializer<'de>>(self, decoder: D) -> Result<Value, D::Error> {
        decoder.deserialize_any(ValueVisitor)
    }
}

struct ObjectVisitor;
impl<'de> Visitor<'de> for ObjectVisitor {
    type Value = Map<String, Value>;

    fn expecting(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        formatter.write_str("a map")
    }

    fn visit_map<M: MapAccess<'de>>(self, mut input: M) -> Result<Self::Value, M::Error> {
        let mut object = Map::new();
        while let Some(key) = input.next_key::<String>()? {
            object.insert(key, input.next_value_seed(ValueSeed)?);
        }
        Ok(object)
    }
}

struct ValueVisitor;
impl<'de> Visitor<'de> for ValueVisitor {
    type Value = Value;

    fn expecting(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        formatter.write_str("any valid JSON value")
    }

    fn visit_bool<E>(self, value: bool) -> Result<Value, E> {
        Ok(Value::Bool(value))
    }

    fn visit_i64<E>(self, value: i64) -> Result<Value, E> {
        Ok(Value::Number(value.into()))
    }

    fn visit_u64<E>(self, value: u64) -> Result<Value, E> {
        Ok(Value::Number(value.into()))
    }

    fn visit_f64<E>(self, value: f64) -> Result<Value, E> {
        Ok(Number::from_f64(value).map_or(Value::Null, Value::Number))
    }

    fn visit_str<E>(self, value: &str) -> Result<Value, E> {
        Ok(Value::String(value.into()))
    }

    fn visit_string<E>(self, value: String) -> Result<Value, E> {
        Ok(Value::String(value))
    }

    fn visit_none<E>(self) -> Result<Value, E> {
        Ok(Value::Null)
    }

    fn visit_some<D: Deserializer<'de>>(self, decoder: D) -> Result<Value, D::Error> {
        ValueSeed.deserialize(decoder)
    }

    fn visit_unit<E>(self) -> Result<Value, E> {
        Ok(Value::Null)
    }

    fn visit_seq<S: SeqAccess<'de>>(self, mut input: S) -> Result<Value, S::Error> {
        let mut array = Vec::new();
        while let Some(value) = input.next_element_seed(ValueSeed)? {
            array.push(value);
        }
        Ok(Value::Array(array))
    }

    fn visit_map<M: MapAccess<'de>>(self, input: M) -> Result<Value, M::Error> {
        ObjectVisitor.visit_map(input).map(Value::Object)
    }
}

#[cfg(test)]
mod tests;
