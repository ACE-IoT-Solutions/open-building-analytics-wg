//! Local insertion-order sidecar; other profiles retain their existing JSON map semantics.
use super::{admission, Error};
use serde::{
    de::{MapAccess, Visitor},
    Deserialize, Deserializer,
};
use serde_json::{value::RawValue, Value};
use std::fmt;
#[derive(Default)]
pub(super) struct Order {
    pub parameters: Vec<String>,
    pub roles: Vec<Vec<String>>,
}
struct Object(Vec<(String, Box<RawValue>)>);
impl<'de> Deserialize<'de> for Object {
    fn deserialize<D: Deserializer<'de>>(deserializer: D) -> Result<Self, D::Error> {
        struct ObjectVisitor;
        impl<'de> Visitor<'de> for ObjectVisitor {
            type Value = Object;
            fn expecting(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
                formatter.write_str("JSON object")
            }
            fn visit_map<M: MapAccess<'de>>(self, mut map: M) -> Result<Object, M::Error> {
                let mut pairs = Vec::new();
                while let Some(pair) = map.next_entry()? {
                    pairs.push(pair);
                }
                Ok(Object(pairs))
            }
        }
        deserializer.deserialize_map(ObjectVisitor)
    }
}
fn object(raw: &str) -> Option<Object> {
    serde_json::from_str(raw).ok()
}
fn member<'a>(object: &'a Object, name: &str) -> Option<&'a str> {
    object
        .0
        .iter()
        .rev()
        .find(|(key, _)| key == name)
        .map(|(_, raw)| raw.get())
}
fn keys(raw: &str) -> Vec<String> {
    let mut keys = Vec::new();
    if let Some(object) = object(raw) {
        for (key, _) in object.0 {
            // Match the frozen map policy: duplicate names retain first position, last value.
            if !keys.contains(&key) {
                keys.push(key);
            }
        }
    }
    keys
}
fn project(raw: &RawValue, depth: usize) -> Result<Value, Error> {
    let shape = || admission::fail("shape", "");
    match raw.get().as_bytes()[0] {
        b'{' => {
            // Retain serde's existing maximum container nesting; a container at depth 127
            // exhausts the ordinary Value deserializer's initial recursion budget of 128.
            if depth >= 127 {
                return Err(shape());
            }
            let Object(pairs) = serde_json::from_str(raw.get()).map_err(|_| shape())?;
            let mut result = serde_json::Map::new();
            for (key, value) in pairs {
                result.insert(key, project(&value, depth + 1)?);
            }
            Ok(Value::Object(result))
        }
        b'[' => {
            if depth >= 127 {
                return Err(shape());
            }
            let values: Vec<Box<RawValue>> =
                serde_json::from_str(raw.get()).map_err(|_| shape())?;
            values
                .iter()
                .map(|value| project(value, depth + 1))
                .collect::<Result<Vec<_>, _>>()
                .map(Value::Array)
        }
        // Only JSON scalar lexemes reach Value deserialization. Literal object keys can
        // therefore never invoke serde's private arbitrary-precision number sentinel.
        _ => serde_json::from_str(raw.get()).map_err(|_| shape()),
    }
}
pub(super) fn parse(text: &str) -> Result<(Value, Order), Error> {
    let raw: Box<RawValue> =
        serde_json::from_str(text).map_err(|_| admission::fail("shape", ""))?;
    let value = project(&raw, 0)?;
    let mut order = Order::default();
    if let Some(top) = object(text) {
        if let Some(raw) = member(&top, "parameters") {
            order.parameters = keys(raw);
        }
        if let Some(rows) = member(&top, "history")
            .and_then(|raw| serde_json::from_str::<Vec<Box<RawValue>>>(raw).ok())
        {
            for row in rows {
                let roles = object(row.get()).and_then(|row| member(&row, "values").map(keys));
                order.roles.push(roles.unwrap_or_default());
            }
        }
    }
    Ok((value, order))
}
