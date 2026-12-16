//! Preserve the trusted pinned schema's declaration order without global serde features.
use serde::de::{Deserializer, MapAccess, Visitor};
use serde::Deserialize;
use serde_json::{value::RawValue, Value};
use std::{collections::BTreeMap, fmt, sync::OnceLock};
struct Pairs(Vec<(String, Box<RawValue>)>);
impl<'de> Deserialize<'de> for Pairs {
    fn deserialize<D: Deserializer<'de>>(d: D) -> Result<Self, D::Error> {
        struct Ordered;
        impl<'de> Visitor<'de> for Ordered {
            type Value = Pairs;
            fn expecting(&self, f: &mut fmt::Formatter) -> fmt::Result {
                f.write_str("trusted schema object")
            }
            fn visit_map<M: MapAccess<'de>>(self, mut m: M) -> Result<Pairs, M::Error> {
                let mut pairs = Vec::new();
                while let Some(pair) = m.next_entry()? {
                    pairs.push(pair);
                }
                Ok(Pairs(pairs))
            }
        }
        d.deserialize_map(Ordered)
    }
}
fn collect(raw: &str, index: &mut BTreeMap<String, Vec<String>>) {
    let value: Value = serde_json::from_str(raw).expect("pinned schema JSON");
    if value.is_object() {
        let Pairs(pairs) = serde_json::from_str(raw).expect("trusted object pairs");
        if let Some((_, properties)) = pairs.iter().find(|(k, _)| k == "properties") {
            let Pairs(ordered) = serde_json::from_str(properties.get()).expect("schema properties");
            let order: Vec<_> = ordered.into_iter().map(|(k, _)| k).collect();
            let key = value.to_string();
            if let Some(previous) = index.insert(key, order.clone()) {
                assert_eq!(previous, order, "ambiguous trusted schema property order");
            }
        }
        for (_, child) in pairs {
            collect(child.get(), index);
        }
    } else if value.is_array() {
        let children: Vec<Box<RawValue>> = serde_json::from_str(raw).expect("trusted array");
        for child in children {
            collect(child.get(), index);
        }
    }
}
pub(super) fn properties(schema: &Value) -> Vec<(&String, &Value)> {
    static ORDER: OnceLock<BTreeMap<String, Vec<String>>> = OnceLock::new();
    let index = ORDER.get_or_init(|| {
        let mut index = BTreeMap::new();
        collect(include_str!("binding.json"), &mut index);
        index
    });
    let properties = schema["properties"].as_object().expect("schema properties");
    index[&schema.to_string()]
        .iter()
        .map(|k| properties.get_key_value(k).expect("pinned property"))
        .collect()
}
#[cfg(test)]
mod tests {
    #[test]
    fn pinned_orders_are_unambiguous() {
        let s = serde_json::from_str(include_str!("binding.json")).unwrap();
        let order: Vec<_> = super::properties(&s)
            .iter()
            .map(|(k, _)| k.as_str())
            .collect();
        assert_eq!(
            &order[..4],
            &[
                "family",
                "hardwareId",
                "heatingInstalled",
                "coolingInstalled"
            ]
        );
    }
}
