//! Compile-time dimensions, value types and references. Never evaluates row values.
use serde_json::Value;
use std::collections::BTreeMap;
#[derive(Clone, Debug, PartialEq)]
enum Type {
    Boolean,
    Number(Option<BTreeMap<&'static str, f64>>),
}
fn unit(s: &str) -> Result<Type, String> {
    let base = match s {
        "°C" | "degC" | "K" => Some("temperature"),
        "Pa" => Some("pressure"),
        "s" => Some("time"),
        "1" | "%" => None,
        "m³/s" | "m3/s" => Some("flow"),
        _ => return Err(format!("unsupported_unit:{s}")),
    };
    Ok(Type::Number(Some(
        base.map(|n| BTreeMap::from([(n, 1.)])).unwrap_or_default(),
    )))
}
fn compatible(a: Type, b: Type) -> Result<Type, String> {
    match (a, b) {
        (Type::Number(None), t @ Type::Number(_)) | (t @ Type::Number(_), Type::Number(None)) => {
            Ok(t)
        }
        (a @ Type::Number(_), b @ Type::Number(_)) if a == b => Ok(a),
        _ => Err("incompatible_dimensions_or_types".into()),
    }
}
fn dimension(t: Type) -> Result<BTreeMap<&'static str, f64>, String> {
    match t {
        Type::Number(d) => Ok(d.unwrap_or_default()),
        _ => Err("expected_numeric".into()),
    }
}
fn check(n: &Value, card: &Value) -> Result<Type, String> {
    let object = n.as_object().ok_or("invalid_expression_shape")?;
    let alternatives = ["role", "parameter", "constant", "op"]
        .iter()
        .filter(|key| object.contains_key(**key))
        .count();
    if alternatives != 1 {
        return Err("invalid_expression_shape".into());
    }
    let allowed = if object.contains_key("role") {
        vec!["role", "stage"]
    } else if object.contains_key("op") {
        vec!["op", "args"]
    } else if object.contains_key("parameter") {
        vec!["parameter"]
    } else {
        vec!["constant"]
    };
    if object.keys().any(|k| !allowed.contains(&k.as_str())) {
        return Err("invalid_expression_shape".into());
    }
    if let Some(role) = n["role"].as_str() {
        let r = card["roles"]["required"]
            .as_array()
            .ok_or("missing_roles")?
            .iter()
            .find(|r| r["name"] == role)
            .ok_or_else(|| format!("unknown_role:{role}"))?;
        if let Some(stage) = n["stage"].as_str() {
            if !["current", "processed"].contains(&stage) {
                return Err(format!("unsupported_role_stage:{stage}"));
            }
            if stage == "processed"
                && !card["pipeline"]["smoothing"]["windows"]
                    .as_array()
                    .is_some_and(|ws| ws.iter().any(|w| w["role"] == role))
            {
                return Err(format!("undeclared_processed_role:{role}"));
            }
        }
        return unit(r["unit"].as_str().ok_or("missing_role_unit")?);
    }
    if let Some(param) = n["parameter"].as_str() {
        let p = card["parameters"]
            .as_array()
            .ok_or("missing_parameters")?
            .iter()
            .find(|p| p["name"] == param)
            .ok_or_else(|| format!("unknown_parameter:{param}"))?;
        return unit(p["unit"].as_str().ok_or("missing_parameter_unit")?);
    }
    if n["constant"].is_boolean() {
        return Ok(Type::Boolean);
    }
    if let Some(v) = n["constant"].as_f64() {
        return if v.is_finite() {
            Ok(Type::Number(None))
        } else {
            Err("nonfinite_constant".into())
        };
    }
    let op = n["op"].as_str().ok_or("missing_operator")?;
    let args = n["args"].as_array().ok_or("missing_arguments")?;
    let bounds = match op {
        "not" | "abs" | "sqrt" | "isNull" => (1, 1),
        "add" | "mul" | "min" | "max" | "and" | "or" => (2, usize::MAX),
        "sub" | "div" | "lt" | "gt" | "lte" | "gte" | "eq" | "countTransitions"
        | "rollingRange" => (2, 2),
        _ => return Err(format!("unsupported_operator:{op}")),
    };
    if args.len() < bounds.0 || args.len() > bounds.1 {
        return Err(format!("unsupported_arity:{op}"));
    }
    let types = args
        .iter()
        .map(|n| check(n, card))
        .collect::<Result<Vec<_>, _>>()?;
    match op {
        "isNull" => Ok(Type::Boolean),
        "and" | "or" | "not" => {
            if types.iter().all(|t| *t == Type::Boolean) {
                Ok(Type::Boolean)
            } else {
                Err("expected_boolean".into())
            }
        }
        "mul" | "div" => {
            let mut d = dimension(types[0].clone())?;
            for t in &types[1..] {
                for (k, v) in dimension(t.clone())? {
                    *d.entry(k).or_default() += if op == "div" { -v } else { v };
                }
            }
            d.retain(|_, v| *v != 0.);
            Ok(Type::Number(Some(d)))
        }
        "sqrt" => {
            let mut d = dimension(types[0].clone())?;
            for v in d.values_mut() {
                *v /= 2.;
            }
            Ok(Type::Number(Some(d)))
        }
        "abs" => {
            dimension(types[0].clone())?;
            Ok(types[0].clone())
        }
        "countTransitions" | "rollingRange" => {
            dimension(types[0].clone())?;
            compatible(types[1].clone(), unit("s")?)?;
            if op == "countTransitions" {
                unit("1")
            } else {
                Ok(types[0].clone())
            }
        }
        _ => {
            let result = types[1..]
                .iter()
                .try_fold(types[0].clone(), |a, b| compatible(a, b.clone()))?;
            if ["lt", "lte", "gt", "gte", "eq"].contains(&op) {
                Ok(Type::Boolean)
            } else {
                Ok(result)
            }
        }
    }
}
pub fn card(card: &Value) -> Result<(), String> {
    if card["logic"]["kind"] != "expression" {
        return Err("unsupported_procedural_logic".into());
    }
    if check(&card["logic"]["expression"], card)? != Type::Boolean {
        return Err("nonboolean_fault_expression".into());
    }
    if let Some(qa) = card["pipeline"].get("inputEligibility") {
        if check(qa, card)? != Type::Boolean {
            return Err("nonboolean_input_eligibility".into());
        }
    }
    Ok(())
}
