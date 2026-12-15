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
// Borrow raw tokens from the caller's immutable text, rather than copying each
// enclosing subtree again as traversal descends through history/row/values.
struct Object<'a>(Vec<(String, &'a RawValue)>);
impl<'de> Deserialize<'de> for Object<'de> {
    fn deserialize<D: Deserializer<'de>>(deserializer: D) -> Result<Self, D::Error> {
        struct ObjectVisitor;
        impl<'de> Visitor<'de> for ObjectVisitor {
            type Value = Object<'de>;
            fn expecting(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
                formatter.write_str("JSON object")
            }
            fn visit_map<M: MapAccess<'de>>(self, mut map: M) -> Result<Object<'de>, M::Error> {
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
#[derive(Clone, Copy)]
enum Scope {
    Top,
    Parameters,
    History,
    Row(usize),
    Values(usize),
    Other,
}
impl Scope {
    fn member(self, key: &str) -> Self {
        match (self, key) {
            (Self::Top, "parameters") => Self::Parameters,
            (Self::Top, "history") => Self::History,
            (Self::Row(index), "values") => Self::Values(index),
            _ => Self::Other,
        }
    }
}
fn project(raw: &RawValue, depth: usize, scope: Scope, order: &mut Order) -> Result<Value, Error> {
    let shape = || admission::fail("shape", "");
    // A duplicate container replaces both its value and its order sidecar. Keys
    // within the selected container retain first position and last duplicate value.
    match scope {
        Scope::Parameters => order.parameters.clear(),
        Scope::History => order.roles.clear(),
        Scope::Values(index) => order.roles[index].clear(),
        _ => (),
    }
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
                insert_projected(&mut result, key, value, depth, scope, order)?;
            }
            Ok(Value::Object(result))
        }
        b'[' => {
            if depth >= 127 {
                return Err(shape());
            }
            let values: Vec<&RawValue> = serde_json::from_str(raw.get()).map_err(|_| shape())?;
            if matches!(scope, Scope::History) {
                order.roles.resize_with(values.len(), Vec::new);
            }
            values
                .iter()
                .enumerate()
                .map(|(index, value)| {
                    let child = if matches!(scope, Scope::History) {
                        Scope::Row(index)
                    } else {
                        Scope::Other
                    };
                    project(value, depth + 1, child, order)
                })
                .collect::<Result<Vec<_>, _>>()
                .map(Value::Array)
        }
        // Only JSON scalar lexemes reach Value deserialization. Literal object keys can
        // therefore never invoke serde's private arbitrary-precision number sentinel.
        _ => serde_json::from_str(raw.get()).map_err(|_| shape()),
    }
}
fn insert_projected(
    result: &mut serde_json::Map<String, Value>,
    key: String,
    value: &RawValue,
    depth: usize,
    scope: Scope,
    order: &mut Order,
) -> Result<(), Error> {
    let keys = match scope {
        Scope::Parameters => Some(&mut order.parameters),
        Scope::Values(index) => Some(&mut order.roles[index]),
        _ => None,
    };
    if let Some(keys) = keys {
        if !keys.contains(&key) {
            keys.push(key.clone());
        }
    }
    let value = project(value, depth + 1, scope.member(&key), order)?;
    result.insert(key, value);
    Ok(())
}

// Retain only an owned ordinary-JSON history and its source key order.
pub(super) struct History {
    token: String,
    value: Value,
    roles: Vec<Vec<String>>,
}
pub(super) struct Parsed {
    pub value: Value,
    pub order: Order,
    history_token: Option<String>,
}
impl Parsed {
    pub fn take_history(&mut self) -> Option<History> {
        let token = self.history_token.take()?;
        let value = self.value.as_object_mut()?.remove("history")?;
        Some(History {
            token,
            value,
            roles: std::mem::take(&mut self.order.roles),
        })
    }
}
pub(super) fn parse_reusing(text: &str, mut previous: Option<History>) -> Result<Parsed, Error> {
    let shape = || admission::fail("shape", "");
    let mut order = Order::default();
    // Object decoding already validates the full original text. Skip only JSON's
    // four legal whitespace bytes when choosing it; other roots retain their parser.
    let first = text
        .bytes()
        .find(|byte| !matches!(byte, b' ' | b'\t' | b'\r' | b'\n'));
    if first != Some(b'{') {
        let raw: &RawValue = serde_json::from_str(text).map_err(|_| shape())?;
        return Ok(Parsed {
            value: project(raw, 0, Scope::Top, &mut order)?,
            order,
            history_token: None,
        });
    }
    let Object(pairs) = serde_json::from_str(text).map_err(|_| shape())?;
    let selected = pairs.iter().rposition(|(key, _)| key == "history");
    let mut result = serde_json::Map::new();
    let mut history_token = None;
    for (index, (key, value)) in pairs.into_iter().enumerate() {
        if Some(index) == selected {
            if previous
                .as_ref()
                .is_some_and(|old| old.token == value.get())
            {
                let old = previous.take().expect("matching owned history");
                order.roles = old.roles;
                history_token = Some(old.token);
                result.insert(key, old.value);
                continue;
            }
            history_token = Some(value.get().to_owned());
        }
        // Earlier duplicate histories still undergo full projection and depth checks.
        // Every other field is always decoded from this call's original text.
        insert_projected(&mut result, key, value, 0, Scope::Top, &mut order)?;
    }
    Ok(Parsed {
        value: Value::Object(result),
        order,
        history_token,
    })
}
pub(super) fn parse(text: &str) -> Result<(Value, Order), Error> {
    let raw: &RawValue = serde_json::from_str(text).map_err(|_| admission::fail("shape", ""))?;
    let mut order = Order::default();
    let value = project(raw, 0, Scope::Top, &mut order)?;
    Ok((value, order))
}
