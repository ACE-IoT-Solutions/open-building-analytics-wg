//! Local strict, ordered JSON kinds. No global decoder or feature-policy changes.
use super::{Error, Result};
use serde::de::{Error as DeError, MapAccess, SeqAccess, Visitor};
use serde::Deserializer;
use serde_json::value::RawValue;
use std::{collections::HashSet, fmt};

#[derive(Clone, Debug)]
pub(super) enum Node {
    Null,
    Bool,
    Number(String),
    String(String),
    Array(Vec<Node>),
    Object(Vec<(String, Node)>),
}
impl Node {
    pub(super) fn get(&self, key: &str) -> Option<&Node> {
        match self {
            Self::Object(items) => items
                .iter()
                .find(|(name, _)| name == key)
                .map(|(_, value)| value),
            _ => None,
        }
    }
    pub(super) fn string(&self) -> Option<&str> {
        match self {
            Self::String(value) => Some(value),
            _ => None,
        }
    }
    pub(super) fn number(&self) -> Option<f64> {
        match self {
            Self::Number(text) => text.parse().ok(),
            _ => None,
        }
    }
    pub(super) fn array(&self) -> Option<&[Node]> {
        match self {
            Self::Array(items) => Some(items),
            _ => None,
        }
    }
}
fn strict(message: impl ToString) -> Error {
    Error::new("strict_json", "", message.to_string())
}
fn budget(bytes: &[u8]) -> Result<()> {
    let mut depth = 0_i32;
    let (mut quoted, mut escaped) = (false, false);
    for &byte in bytes {
        if quoted {
            if escaped {
                escaped = false;
            } else if byte == b'\\' {
                escaped = true;
            } else if byte == b'"' {
                quoted = false;
            }
        } else {
            match byte {
                b'"' => quoted = true,
                b'{' | b'[' => {
                    depth += 1;
                    if depth > 96 {
                        return Err(strict("Draft JSON container depth exceeds96"));
                    }
                }
                b'}' | b']' => depth -= 1,
                _ => (),
            }
        }
    }
    Ok(())
}
pub(super) fn parse(bytes: &[u8]) -> Result<Node> {
    let text = std::str::from_utf8(bytes).map_err(strict)?;
    budget(bytes)?;
    let raw: &RawValue = serde_json::from_str(text).map_err(strict)?;
    project(raw).map_err(strict)
}
fn project(raw: &RawValue) -> std::result::Result<Node, serde_json::Error> {
    match raw.get().as_bytes()[0] {
        b'{' => serde_json::Deserializer::from_str(raw.get()).deserialize_map(Object),
        b'[' => serde_json::Deserializer::from_str(raw.get()).deserialize_seq(Array),
        b'"' => serde_json::from_str(raw.get()).map(Node::String),
        b'n' => Ok(Node::Null),
        b't' | b'f' => Ok(Node::Bool),
        _ => Ok(Node::Number(raw.get().to_owned())),
    }
}
struct Object;
impl<'de> Visitor<'de> for Object {
    type Value = Node;
    fn expecting(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str("JSON object")
    }
    fn visit_map<M: MapAccess<'de>>(self, mut map: M) -> std::result::Result<Node, M::Error> {
        let (mut seen, mut items) = (HashSet::new(), Vec::new());
        while let Some((name, raw)) = map.next_entry::<String, &'de RawValue>()? {
            if !seen.insert(name.clone()) {
                return Err(M::Error::custom("Duplicate decoded JSON key"));
            }
            items.push((name, project(raw).map_err(M::Error::custom)?));
        }
        Ok(Node::Object(items))
    }
}
struct Array;
impl<'de> Visitor<'de> for Array {
    type Value = Node;
    fn expecting(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str("JSON array")
    }
    fn visit_seq<S: SeqAccess<'de>>(self, mut seq: S) -> std::result::Result<Node, S::Error> {
        let mut items = Vec::new();
        while let Some(raw) = seq.next_element::<&'de RawValue>()? {
            items.push(project(raw).map_err(S::Error::custom)?);
        }
        Ok(Node::Array(items))
    }
}
pub(super) fn closed<'a>(
    node: &'a Node,
    required: &[&str],
    optional: &[&str],
    code: &'static str,
    path: &str,
) -> Result<&'a [(String, Node)]> {
    let Node::Object(items) = node else {
        return Err(Error::new(code, path, "Expected closed object"));
    };
    if required.iter().any(|name| node.get(name).is_none())
        || items.iter().any(|(name, _)| {
            !required.contains(&name.as_str()) && !optional.contains(&name.as_str())
        })
    {
        return Err(Error::new(code, path, "Missing or unknown object members"));
    }
    Ok(items)
}
pub(super) fn required<'a>(
    node: &'a Node,
    key: &str,
    code: &'static str,
    path: &str,
) -> Result<&'a Node> {
    node.get(key)
        .ok_or_else(|| Error::new(code, path, "Missing object member"))
}
pub(super) fn finite(node: &Node, code: &'static str, path: &str) -> Result<f64> {
    node.number()
        .filter(|value| value.is_finite())
        .ok_or_else(|| Error::new(code, path, "Expected finite binary64 numeric value"))
}
