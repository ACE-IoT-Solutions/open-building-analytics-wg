//! Assemble already computed owned JSON values without re-serializing their subtrees.
use serde_json::{Map, Value};

pub(super) fn object<const N: usize>(fields: [(&str, Value); N]) -> Value {
    Value::Object(Map::from_iter(
        fields
            .into_iter()
            .map(|(key, value)| (key.to_owned(), value)),
    ))
}
