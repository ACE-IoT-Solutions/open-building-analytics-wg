//! Original resolved defaults/legacy precedence over owned ordered mappings.
//! Public mapping construction/error priority is a separate unfinished wire phase.
use super::{
    defaults::{self, Rule},
    float_repr, parameter_float,
    scalar::Kind,
    wire::{Number, Value},
};
use num_bigint::BigInt;

pub(super) type Mapping = Vec<(String, Value)>;
type ResolvedMapping = Vec<(String, Resolved)>;

#[derive(Clone)]
pub(super) enum Resolved {
    Raw(Value),
    Float(f64),
}

#[cfg(test)]
#[path = "fingerprint_controls.rs"]
mod fingerprint_controls;

impl Resolved {
    pub fn float(&self) -> Result<f64, FloatError> {
        match self {
            Self::Raw(value) => float(value),
            Self::Float(value) => Ok(*value),
        }
    }
    pub fn truthy(&self) -> bool {
        match self {
            Self::Raw(value) => value.truthy(),
            Self::Float(value) => *value != 0.0,
        }
    }
    fn safe_wire(&self) -> Value {
        match self {
            Self::Raw(value) => value.clone(),
            Self::Float(value) if value.is_finite() => Value::Number(Number {
                lexeme: float_repr::decimal(*value),
                integer: false,
            }),
            Self::Float(_) => Value::Null,
        }
    }
}

#[derive(Clone)]
pub(super) struct Parameters {
    values: ResolvedMapping,
    keys: Option<ParameterKeys>,
}
/// Original resolved dictionary key provenance, before evidence.json_safe.
/// Source's explicit str(k) occurs only at that later authenticated phase.
#[derive(Clone, Debug)]
pub(super) struct ParameterKeys {
    pub order: Vec<super::parameter_dict::Key>,
    pub foreign: Vec<(super::parameter_dict::Key, Value)>,
}

#[derive(Debug, PartialEq, Eq)]
pub(super) enum FloatError {
    Type(&'static str),
    Value,
    Overflow,
}

fn get<'a>(mapping: &'a [(String, Value)], key: &str) -> Option<&'a Value> {
    mapping
        .iter()
        .find(|(name, _)| name == key)
        .map(|(_, value)| value)
}

fn put(mapping: &mut Mapping, key: &str, value: Value) {
    if let Some((_, old)) = mapping.iter_mut().find(|(name, _)| name == key) {
        *old = value;
    } else {
        mapping.push((key.into(), value));
    }
}

fn resolved<'a>(mapping: &'a ResolvedMapping, key: &str) -> Option<&'a Resolved> {
    mapping
        .iter()
        .find(|(name, _)| name == key)
        .map(|(_, value)| value)
}

fn put_resolved(mapping: &mut ResolvedMapping, key: &str, value: Resolved) {
    if let Some((_, old)) = mapping.iter_mut().find(|(name, _)| name == key) {
        *old = value;
    } else {
        mapping.push((key.into(), value));
    }
}

pub(super) fn float(value: &Value) -> Result<f64, FloatError> {
    let kind = match value {
        Value::Null => return Err(FloatError::Type("NoneType")),
        Value::Array(_) => return Err(FloatError::Type("list")),
        Value::Object(_) => return Err(FloatError::Type("dict")),
        Value::Boolean(value) => Kind::Boolean(*value),
        Value::String(value) => Kind::Text(value.clone()),
        Value::Number(number) if number.integer => Kind::Integer(
            number
                .lexeme
                .parse::<BigInt>()
                .expect("validated integer lexeme"),
        ),
        Value::Number(number) => Kind::Float(number.lexeme.parse().map_err(|_| FloatError::Value)?),
    };
    parameter_float::convert(&kind).map_err(|error| match error {
        parameter_float::Error::Type | parameter_float::Error::UnimplementedObject => {
            FloatError::Type("object")
        }
        parameter_float::Error::Value => FloatError::Value,
        parameter_float::Error::Overflow => FloatError::Overflow,
    })
}

pub(super) fn resolve(rule: Rule, by_rule: &[(String, Mapping)]) -> Result<Parameters, FloatError> {
    let overrides = by_rule
        .iter()
        .find(|(name, _)| name == rule.source_id())
        .map_or_else(Vec::new, |(_, mapping)| mapping.clone());
    resolve_selected(rule, by_rule, overrides)
}
fn resolve_selected(
    rule: Rule,
    by_rule: &[(String, Mapping)],
    mut overrides: Mapping,
) -> Result<Parameters, FloatError> {
    let mut values: ResolvedMapping = defaults::values(rule)
        .into_iter()
        .map(|(name, value)| (name.into(), Resolved::Float(value)))
        .collect();
    if get(&overrides, "require_run_proof").is_none() {
        if let Some(legacy) = get(&overrides, "require_operational_gate")
            .filter(|value| **value != Value::Null)
            .cloned()
        {
            put(&mut overrides, "require_run_proof", legacy);
        }
    }
    for (name, value) in &overrides {
        put_resolved(&mut values, name, Resolved::Raw(value.clone()));
    }
    if matches!(rule, Rule::Spike) {
        if let Some(value @ Value::Number(_)) = get(&overrides, "minimum_active_coverage_pct") {
            put_resolved(
                &mut values,
                "minimum_active_coverage_pct",
                Resolved::Float(float(value)? / 100.0),
            );
        }
    }
    for (_, mapping) in by_rule {
        if let Some(schedule) = get(mapping, "occupancy_schedule") {
            if resolved(&values, "occupancy_schedule").is_none() {
                put_resolved(
                    &mut values,
                    "occupancy_schedule",
                    Resolved::Raw(schedule.clone()),
                );
            }
            break;
        }
    }
    // Original zone-band overlay cannot replace one of these four defaults:
    // no comfort pair exists unless explicitly supplied by the selected rule.
    // Raw zone-band validation belongs to the complete source context owner.
    Ok(Parameters { values, keys: None })
}

/// Raw dict(sequence) has already been constructed at the real runner phase.
/// Cross-rule inheritance still reads only originally-dict values.
pub(super) fn resolve_constructed(
    rule: Rule,
    cross: &[(String, Mapping)],
    mut overrides: super::parameter_dict::Dictionary,
) -> Result<Parameters, FloatError> {
    use super::parameter_dict::{Dictionary, Key};
    if overrides.get("require_run_proof").is_none() {
        if let Some(value) = overrides
            .get("require_operational_gate")
            .filter(|v| **v != Value::Null)
            .cloned()
        {
            overrides.insert(Key::Text("require_run_proof".into()), value);
        }
    }
    let mut result = resolve_selected(rule, cross, overrides.strings())?;
    let foreign = overrides
        .entries
        .iter()
        .filter(|(k, _)| !matches!(k, Key::Text(_)))
        .cloned()
        .collect::<Vec<_>>();
    if !foreign.is_empty() {
        let mut order = defaults::values(rule)
            .into_iter()
            .map(|(k, _)| Key::Text(k.into()))
            .collect::<Vec<_>>();
        for (key, _) in &overrides.entries {
            if !Dictionary::contains_key(&order, key) {
                order.push(key.clone())
            }
        }
        for (key, _) in &result.values {
            let key = Key::Text(key.clone());
            if !Dictionary::contains_key(&order, &key) {
                order.push(key)
            }
        }
        result.keys = Some(ParameterKeys { order, foreign });
    }
    Ok(result)
}

impl Parameters {
    /// Original runner copies the resolved dict AFTER fingerprinting when the
    /// global switch is off. Other fields and raw scalar kinds stay unchanged.
    pub fn sweep_ungated(&self) -> Self {
        let mut result = self.clone();
        put_resolved(
            &mut result.values,
            "require_run_proof",
            Resolved::Raw(Value::Number(Number {
                lexeme: "0".into(),
                integer: true,
            })),
        );
        if let Some(keys) = &mut result.keys {
            let key = super::parameter_dict::Key::Text("require_run_proof".into());
            if !super::parameter_dict::Dictionary::contains_key(&keys.order, &key) {
                keys.order.push(key)
            }
        }
        result
    }
    pub fn get(&self, key: &str) -> Option<&Resolved> {
        resolved(&self.values, key)
    }
    pub fn number(&self, key: &str, fallback: f64) -> Result<f64, FloatError> {
        let Some(value) = self.get(key) else {
            return Ok(fallback);
        };
        match value.float() {
            Err(FloatError::Type(_) | FloatError::Value) => Ok(fallback),
            other => other,
        }
    }
    pub fn delay(&self, rule: Rule) -> Result<f64, FloatError> {
        if let Some(value) = self.get("confirm_min") {
            return value.float().map(|value| value * 60.0);
        }
        Ok(if matches!(rule, Rule::Stale) {
            0.0
        } else {
            300.0
        })
    }
    pub fn scale(&self, role: &str, kind: &str) -> Result<f64, FloatError> {
        let key = format!(
            "{kind}_scale_{}",
            super::units::type_name(role).to_lowercase()
        );
        let Some(value) = self.get(&key).filter(|value| value.truthy()) else {
            return Ok(1.0);
        };
        match value.float() {
            Err(FloatError::Type(_) | FloatError::Value) => Ok(1.0),
            other => other,
        }
    }
    pub fn fingerprint_record(
        &self,
        rule: Rule,
        gates: bool,
    ) -> Result<Value, super::fingerprint_safe::Error> {
        use super::parameter_dict::{Dictionary, Key};
        let entries = if let Some(keys) = &self.keys {
            let mut entries = Vec::with_capacity(keys.order.len());
            for key in &keys.order {
                let value = match key {
                    Key::Text(name) => self
                        .values
                        .iter()
                        .find(|(k, _)| k == name)
                        .map(|(_, value)| value.safe_wire()),
                    _ => keys
                        .foreign
                        .iter()
                        .find(|(k, _)| Dictionary::contains_key(std::slice::from_ref(k), key))
                        .map(|(_, value)| value.clone()),
                }
                .ok_or(super::fingerprint_safe::Error::Invariant(
                    "resolved parameter key identity",
                ))?;
                entries.push((key.clone(), value));
            }
            entries
        } else {
            self.values
                .iter()
                .map(|(name, value)| (Key::Text(name.clone()), value.safe_wire()))
                .collect()
        };
        let params = super::fingerprint_safe::mapping(&Dictionary { entries })?;
        Ok(Value::Object(vec![
            ("rule_id".into(), Value::String(rule.source_id().into())),
            ("params".into(), params),
            ("gates".into(), Value::Boolean(gates)),
        ]))
    }
}
