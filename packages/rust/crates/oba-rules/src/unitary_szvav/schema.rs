//! Closed source binding schema admission, retaining source property declaration order.
use super::strict;
use serde_json::Value;
pub fn pointer(key: &str) -> String {
    key.replace('~', "~0").replace('/', "~1")
}
pub fn validate(value: &Value, raw_schema: &str, path: &str) -> Result<(), String> {
    let schema: Value = serde_json::from_str(raw_schema).expect("pinned schema");
    if let Some(options) = schema["oneOf"].as_array() {
        let raw = strict::members(raw_schema)
            .unwrap()
            .into_iter()
            .find(|(k, _)| k == "oneOf")
            .unwrap()
            .1;
        // Each alternative is serialized independently: source property order remains available below.
        let alternatives = raw_array(raw);
        if options
            .iter()
            .zip(&alternatives)
            .filter(|(_, raw)| validate(value, raw, path).is_ok())
            .count()
            != 1
        {
            return Err(path.into());
        }
        return Ok(());
    }
    if let Some(expected) = schema.get("const") {
        if !equivalent(value, expected) {
            return Err(path.into());
        }
    }
    if let Some(variants) = schema["enum"].as_array() {
        if !variants.iter().any(|variant| equivalent(value, variant)) {
            return Err(path.into());
        }
    }
    if let Some(kind) = schema["type"].as_str() {
        let good = match kind {
            "object" => value.is_object(),
            "array" => value.is_array(),
            "string" => value.is_string(),
            "boolean" => value.is_boolean(),
            "null" => value.is_null(),
            "number" => number(value).is_some(),
            _ => false,
        };
        if !good {
            return Err(path.into());
        }
    }
    if let Some(text) = value.as_str() {
        if schema["minLength"]
            .as_u64()
            .is_some_and(|n| text.chars().count() < (n as usize))
        {
            return Err(path.into());
        }
    }
    if value.is_number() {
        let n = number(value).ok_or_else(|| path.to_string())?;
        if schema["minimum"].as_f64().is_some_and(|x| n < x)
            || schema["maximum"].as_f64().is_some_and(|x| n > x)
            || schema["exclusiveMinimum"].as_f64().is_some_and(|x| n <= x)
        {
            return Err(path.into());
        }
    }
    if let Some(object) = value.as_object() {
        let properties_raw = strict::members(raw_schema)
            .unwrap()
            .into_iter()
            .find(|(k, _)| k == "properties")
            .map(|(_, v)| v);
        let properties = properties_raw
            .map(|raw| strict::members(raw).unwrap())
            .unwrap_or_default();
        let required = schema["required"].as_array();
        // Visit known properties in declaration order, including required holes.
        for (key, child) in &properties {
            let next = format!("{path}/{}", pointer(key));
            if let Some(member) = object.get(key) {
                validate(member, child, &next)?;
            } else if required.is_some_and(|r| r.iter().any(|v| v.as_str() == Some(key))) {
                return Err(next);
            }
        }
        if let Some(required) = required {
            for key in required {
                let key = key.as_str().unwrap();
                if !object.contains_key(key) {
                    return Err(format!("{path}/{}", pointer(key)));
                }
            }
        }
        if schema["additionalProperties"] == false {
            for key in object.keys() {
                if !properties.iter().any(|(k, _)| k == key) {
                    return Err(format!("{path}/{}", pointer(key)));
                }
            }
        }
    }
    if let Some(array) = value.as_array() {
        if schema["minItems"]
            .as_u64()
            .is_some_and(|n| array.len() < (n as usize))
        {
            return Err(path.into());
        }
        for (i, item) in array.iter().enumerate() {
            if schema["uniqueItems"] == true && array[..i].contains(item) {
                return Err(format!("{path}/{i}"));
            }
            if let Some(child) = schema.get("items") {
                validate(item, &child.to_string(), &format!("{path}/{i}"))?;
            }
        }
    }
    if let Some(all) = schema["allOf"].as_array() {
        for condition in all {
            if let Some(test) = condition.get("if") {
                if validate(value, &test.to_string(), path).is_ok() {
                    if let Some(then) = condition.get("then") {
                        validate(value, &then.to_string(), path)?;
                    }
                }
            }
        }
    }
    Ok(())
}
pub fn number(value: &Value) -> Option<f64> {
    if !value.is_number() {
        return None;
    }
    let n = value.as_f64()?;
    n.is_finite().then_some(n)
}
fn raw_array(raw: &str) -> Vec<String> {
    // Arrays in pinned schemas are parsed as raw values to preserve nested declaration order.
    let values: Vec<&serde_json::value::RawValue> =
        serde_json::from_str(raw).expect("pinned schema array");
    values.into_iter().map(|v| v.get().to_string()).collect()
}

fn equivalent(left: &Value, right: &Value) -> bool {
    match (left, right) {
        (Value::Number(_), Value::Number(_)) => {
            number(left).zip(number(right)).is_some_and(|(a, b)| a == b)
        }
        (Value::Array(a), Value::Array(b)) => {
            a.len() == b.len() && a.iter().zip(b).all(|(a, b)| equivalent(a, b))
        }
        _ => left == right,
    }
}
