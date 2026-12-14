//! Bounded imported-document projection; no override, binding heuristic or rule execution.
use super::Error;
use cdl_model::{DataType, Document, Value};
use std::collections::{BTreeMap, BTreeSet};

fn number(value: &Value) -> Result<f64, Error> {
    match value {
        Value::Real(value) if value.is_finite() => Ok(*value),
        Value::Integer(value) if value.unsigned_abs() <= (1_u64 << 53) => Ok(*value as f64),
        _ => Err(Error(
            "imported numeric value outside exact finite profile".into(),
        )),
    }
}
fn same(kind: &DataType, a: &Value, b: &Value) -> Result<bool, Error> {
    match kind {
        DataType::Real => Ok(number(a)?.to_bits() == number(b)?.to_bits()),
        DataType::Integer => match (a, b) {
            (Value::Integer(a), Value::Integer(b)) => {
                number(&Value::Integer(*a))?;
                number(&Value::Integer(*b))?;
                Ok(a == b)
            }
            _ => Err(Error("imported Integer must use integer literals".into())),
        },
        DataType::Boolean => match (a, b) {
            (Value::Boolean(a), Value::Boolean(b)) => Ok(a == b),
            _ => Err(Error("imported Boolean must use Boolean literals".into())),
        },
        _ => Err(Error("unsupported imported parameter type".into())),
    }
}
pub(super) fn redundant_defaults(document: &Document) -> Result<Document, Error> {
    let errors = cdl_model::validate(document);
    if !errors.is_empty() {
        return Err(Error(format!("invalid imported document: {errors:?}")));
    }
    let class = document
        .library
        .classes
        .get(&document.root.class)
        .ok_or_else(|| Error("missing imported root".into()))?;
    let declarations: BTreeMap<_, _> = class
        .parameters
        .iter()
        .map(|p| (p.name.as_str(), p))
        .collect();
    if declarations.len() != class.parameters.len() {
        return Err(Error("duplicate imported parameter declaration".into()));
    }
    for declaration in declarations.values() {
        let default = declaration
            .default
            .as_ref()
            .ok_or_else(|| Error("imported parameter has no declared default".into()))?;
        same(&declaration.data_type, default, default)?;
    }
    if !document.root.assignments.is_empty()
        && document.root.assignments.len() != declarations.len()
    {
        return Err(Error(
            "imported root bindings must be complete or absent".into(),
        ));
    }
    let mut seen = BTreeSet::new();
    for binding in &document.root.assignments {
        if !seen.insert(binding.name.as_str()) {
            return Err(Error("duplicate imported root binding".into()));
        }
        let declaration = declarations
            .get(binding.name.as_str())
            .ok_or_else(|| Error("unknown imported root binding".into()))?;
        if !same(
            &declaration.data_type,
            &binding.value,
            declaration.default.as_ref().unwrap(),
        )? {
            return Err(Error(
                "imported root binding is not its declared default".into(),
            ));
        }
    }
    let mut result = document.clone();
    result.root.assignments.clear();
    let prefix = format!("{}.", document.root.name);
    let class = result.library.classes.get_mut(&result.root.class).unwrap();
    let body = class
        .body
        .as_mut()
        .ok_or_else(|| Error("missing imported composite body".into()))?;
    for instance in &mut body.instances {
        for assignment in &mut instance.assignments {
            if let Value::Expr(reference) = &mut assignment.value {
                let name = if declarations.contains_key(reference.as_str()) {
                    reference.as_str()
                } else {
                    reference
                        .strip_prefix(&prefix)
                        .filter(|name| declarations.contains_key(*name))
                        .ok_or_else(|| Error("unsupported imported parameter reference".into()))?
                };
                *reference = name.to_owned();
            }
        }
    }
    Ok(result)
}

#[cfg(test)]
#[path = "reexport_tests.rs"]
mod tests;
