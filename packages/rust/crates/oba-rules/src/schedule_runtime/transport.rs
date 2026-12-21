pub(super) fn decode(s: &str) -> serde_json::Result<serde_json::Value> {
    // Borrow lexical spans from the caller instead of allocating a copy at every
    // container level and for every scalar in a full history batch.
    let raw: &serde_json::value::RawValue = serde_json::from_str(s)?;
    fn value(raw: &serde_json::value::RawValue) -> serde_json::Result<serde_json::Value> {
        let s = raw.get();
        Ok(match s.as_bytes()[0] {
            b'{' => {
                let map: std::collections::BTreeMap<String, &serde_json::value::RawValue> =
                    serde_json::from_str(s)?;
                let mut result = serde_json::Map::new();
                for (k, v) in map {
                    result.insert(k, value(v)?);
                }
                serde_json::Value::Object(result)
            }
            b'[' => {
                let a: Vec<&serde_json::value::RawValue> = serde_json::from_str(s)?;
                serde_json::Value::Array(
                    a.iter()
                        .map(|r| value(r))
                        .collect::<serde_json::Result<_>>()?,
                )
            }
            _ => serde_json::from_str(s)?,
        })
    }
    value(raw)
}
