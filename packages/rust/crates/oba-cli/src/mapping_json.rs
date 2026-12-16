//! Reject ambiguous mapping objects while retaining the shared lexical numeric policy.
use serde::{
    de::{Error, MapAccess, SeqAccess, Visitor},
    Deserializer,
};
use serde_json::{value::RawValue, Value};
use std::{collections::BTreeSet, fmt};

pub fn from_slice(bytes: &[u8]) -> Result<Value, serde_json::Error> {
    let raw: &RawValue = serde_json::from_slice(bytes)?;
    validate(raw, 0)?;
    oba_rules::json_transport::from_slice(bytes)
}

fn validate(raw: &RawValue, depth: usize) -> Result<(), serde_json::Error> {
    let object = match raw.get().as_bytes()[0] {
        b'{' => true,
        b'[' => false,
        _ => return Ok(()),
    };
    if depth >= 127 {
        return Err(serde_json::Error::custom("recursion limit exceeded"));
    }
    let mut decoder = serde_json::Deserializer::from_str(raw.get());
    let visitor = UniqueContainers { depth: depth + 1 };
    if object {
        decoder.deserialize_map(visitor)
    } else {
        decoder.deserialize_seq(visitor)
    }
}

struct UniqueContainers {
    depth: usize,
}
impl<'de> Visitor<'de> for UniqueContainers {
    type Value = ();
    fn expecting(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
        formatter.write_str("unambiguous mapping JSON")
    }
    fn visit_map<M: MapAccess<'de>>(self, mut input: M) -> Result<(), M::Error> {
        let mut keys = BTreeSet::new();
        while let Some((key, raw)) = input.next_entry::<String, &'de RawValue>()? {
            if !keys.insert(key) {
                return Err(M::Error::custom("duplicate mapping key"));
            }
            validate(raw, self.depth).map_err(M::Error::custom)?;
        }
        Ok(())
    }
    fn visit_seq<S: SeqAccess<'de>>(self, mut input: S) -> Result<(), S::Error> {
        while let Some(raw) = input.next_element::<&'de RawValue>()? {
            validate(raw, self.depth).map_err(S::Error::custom)?;
        }
        Ok(())
    }
}
