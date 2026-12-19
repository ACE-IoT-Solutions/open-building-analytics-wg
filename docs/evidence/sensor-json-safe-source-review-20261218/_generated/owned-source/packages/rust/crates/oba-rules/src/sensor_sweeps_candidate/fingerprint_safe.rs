//! Reachable original evidence.json_safe for owned scalar/list/dict parameters.
//! Dict keys are Source str(k) BEFORE JSON sorting, with ordered collisions.
//! No arbitrary Python object/Series coercion or foreign __str__ callbacks.
use super::{
    float_repr,
    parameter_dict::{Dictionary, Key},
    wire::{Number, Value},
};

#[derive(Debug)]
pub(super) enum Error {
    Number,
    Invariant(&'static str),
}

/// Ordinary builtin scalar str, only at evidence.py108's authenticated mapping
/// key site. This is not a general request-label or JSON-key coercion policy.
/// The process-dependent huge-integer decimal formatting policy remains a
/// separate unfinished runtime owner; do not install a wire cap/global setter.
fn key_text(key: &Key) -> String {
    match key {
        Key::None => "None".into(),
        Key::Boolean(value) => if *value { "True" } else { "False" }.into(),
        Key::Integer(value) => value.to_str_radix(10),
        Key::Float(value) if value.is_nan() => "nan".into(),
        Key::Float(value) if *value == f64::INFINITY => "inf".into(),
        Key::Float(value) if *value == f64::NEG_INFINITY => "-inf".into(),
        Key::Float(value) => float_repr::decimal(*value),
        Key::Text(value) => value.clone(),
    }
}

fn put(entries: &mut Vec<(String, Value)>, key: String, value: Value) {
    if let Some((_, prior)) = entries.iter_mut().find(|(name, _)| *name == key) {
        *prior = value;
    } else {
        entries.push((key, value));
    }
}

/// Source role=str(k) is threaded through recursion even though the reachable
/// owned scalar/list/dict branches do not inspect it. Original Series summary
/// role-dependent dispatch is a different owner, never fabricated here.
fn safe(value: &Value, role: &str) -> Result<Value, Error> {
    Ok(match value {
        Value::Null | Value::Boolean(_) | Value::String(_) => value.clone(),
        Value::Number(number) if number.integer => value.clone(),
        Value::Number(number) => {
            let actual: f64 = number.lexeme.parse().map_err(|_| Error::Number)?;
            if actual.is_finite() {
                Value::Number(Number {
                    lexeme: float_repr::decimal(actual),
                    integer: false,
                })
            } else {
                Value::Null
            }
        }
        Value::Array(values) => Value::Array(
            values
                .iter()
                .map(|v| safe(v, role))
                .collect::<Result<_, _>>()?,
        ),
        Value::Object(values) => {
            let mut entries = Vec::with_capacity(values.len());
            for (key, value) in values {
                // Nested plain-wire JSON objects already have scalar-Unicode
                // string keys; str(string) is identity, not Rust Debug/repr.
                put(&mut entries, key.clone(), safe(value, key)?);
            }
            Value::Object(entries)
        }
    })
}

pub(super) fn mapping(dictionary: &Dictionary) -> Result<Value, Error> {
    let mut entries = Vec::with_capacity(dictionary.entries.len());
    for (key, value) in &dictionary.entries {
        // Source dict-comprehension evaluates str(k), then recursively converts
        // the value with role=str(k), then inserts/replaces. Distinct original
        // keys can collide AFTER spelling; first string-key position survives.
        let key = key_text(key);
        let value = safe(value, &key)?;
        put(&mut entries, key, value);
    }
    Ok(Value::Object(entries))
}
