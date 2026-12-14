//! Typed S4 expression lowering. This builds standard blocks; it never evaluates observations.
use crate::graph::Graph;
use serde_json::Value;
use std::collections::BTreeMap;

#[derive(Clone)]
pub struct Signal {
    pub value: String,
    pub valid: String,
    pub boolean: bool,
}
pub struct Context {
    pub current: BTreeMap<String, Signal>,
    pub processed: BTreeMap<String, Signal>,
}
fn numeric(g: &mut Graph, value: String, valid: String) -> Signal {
    // NaN and infinities are not numbers in the rule contract. Two strict comparisons
    // detect both finite extremes without relying on not(Less(NaN,...)).
    let max = g.c(f64::MAX);
    let low = g.c(-f64::MAX);
    let above = g.gt(&value, &low);
    let below = g.lt(&value, &max);
    let abs = g.unary("Reals.Abs", &value, &[]);
    let max_delta = g.bin("Reals.Subtract", &abs, &max);
    let epsilon = g.c(f64::MIN_POSITIVE);
    let negative_epsilon = g.c(-f64::MIN_POSITIVE);
    let near_below = g.lt(&max_delta, &epsilon);
    let near_above = g.gt(&max_delta, &negative_epsilon);
    let at_max = g.and(&near_below, &near_above);
    let inner = g.and(&above, &below);
    let finite = g.or(&inner, &at_max);
    let valid = g.and(&valid, &finite);
    Signal {
        value,
        valid,
        boolean: false,
    }
}
pub fn lower(g: &mut Graph, node: &Value, ctx: &Context) -> Result<Signal, String> {
    if let Some(role) = node["role"].as_str() {
        let bank = match node["stage"].as_str() {
            Some("current") => &ctx.current,
            Some("processed") | None => &ctx.processed,
            Some(other) => return Err(format!("unsupported_role_stage:{other}")),
        };
        return bank
            .get(role)
            .cloned()
            .ok_or_else(|| format!("unbound_role:{role}"));
    }
    if let Some(name) = node["parameter"].as_str() {
        let value = g.parameter(name);
        let valid = g.bc(true);
        return Ok(Signal {
            value,
            valid,
            boolean: false,
        });
    }
    if let Some(value) = node["constant"].as_bool() {
        let value = g.bc(value);
        let valid = g.bc(true);
        return Ok(Signal {
            value,
            valid,
            boolean: true,
        });
    }
    if let Some(value) = node["constant"].as_f64() {
        if !value.is_finite() {
            return Err("nonfinite_constant".into());
        }
        let value = g.c(value);
        let valid = g.bc(true);
        return Ok(Signal {
            value,
            valid,
            boolean: false,
        });
    }
    let op = node["op"].as_str().ok_or("missing_operator")?;
    if ["countTransitions", "rollingRange"].contains(&op) {
        let args = node["args"].as_array().ok_or("missing_arguments")?;
        let role = if op == "countTransitions" {
            "operating_state"
        } else {
            "sensor_value"
        };
        if args.len() != 2 || args[0]["role"] != role || args[1]["parameter"] != "windowSeconds" {
            return Err(format!("unsupported_temporal_binding:{op}"));
        }
        return ctx
            .processed
            .get(op)
            .cloned()
            .ok_or_else(|| format!("unsupported_temporal_profile:{op}"));
    }
    let args = node["args"].as_array().ok_or("missing_arguments")?;
    let args = args
        .iter()
        .map(|n| lower(g, n, ctx))
        .collect::<Result<Vec<_>, _>>()?;
    if op == "isNull" {
        if args.len() != 1 {
            return Err("unsupported_arity:isNull".into());
        }
        let value = g.not(&args[0].valid);
        let valid = g.bc(true);
        return Ok(Signal {
            value,
            valid,
            boolean: true,
        });
    }
    if ["add", "mul", "min", "max"].contains(&op) && args.len() > 2 {
        let mut nested =
            serde_json::json!({"op":op,"args":[node["args"][0].clone(),node["args"][1].clone()]});
        for child in &node["args"].as_array().unwrap()[2..] {
            nested = serde_json::json!({"op":op,"args":[nested,child]});
        }
        return lower(g, &nested, ctx);
    }
    let arity = if ["not", "abs", "sqrt"].contains(&op) {
        1
    } else if ["and", "or"].contains(&op) {
        args.len()
    } else {
        2
    };
    if args.len() != arity || arity == 0 {
        return Err(format!("unsupported_arity:{op}"));
    }
    let valid = g.all(&args.iter().map(|a| a.valid.clone()).collect::<Vec<_>>());
    let a = &args[0].value;
    if ["and", "or", "not"].contains(&op) {
        if args.iter().any(|a| !a.boolean) {
            return Err(format!("expected_boolean:{op}"));
        }
        let value = match op {
            "not" => g.not(a),
            "and" => g.all(&args.iter().map(|a| a.value.clone()).collect::<Vec<_>>()),
            _ => args[1..].iter().fold(a.clone(), |x, y| g.or(&x, &y.value)),
        };
        return Ok(Signal {
            value,
            valid,
            boolean: true,
        });
    }
    if args.iter().any(|a| a.boolean) {
        return Err(format!("expected_numeric:{op}"));
    }
    if ["abs", "sqrt"].contains(&op) {
        let (value, domain) = if op == "abs" {
            (g.unary("Reals.Abs", a, &[]), g.bc(true))
        } else {
            super::arithmetic::sqrt(g, a)
        };
        let valid = g.and(&valid, &domain);
        return Ok(numeric(g, value, valid));
    }
    let b = &args[1].value;
    if ["add", "sub", "mul", "div"].contains(&op) {
        let (value, domain) = super::arithmetic::binary(g, op, a, b);
        let valid = g.and(&valid, &domain);
        return Ok(numeric(g, value, valid));
    }
    let value = match op {
        "add" => g.bin("Reals.Add", a, b),
        "sub" => g.bin("Reals.Subtract", a, b),
        "mul" => g.bin("Reals.Multiply", a, b),
        "div" => g.bin("Reals.Divide", a, b),
        "min" => g.bin("Reals.Min", a, b),
        "max" => g.bin("Reals.Max", a, b),
        "gt" => g.gt(a, b),
        "lt" => g.lt(a, b),
        "gte" => g.ge(a, b),
        "lte" => g.le(a, b),
        "eq" => {
            let le = g.le(a, b);
            let ge = g.ge(a, b);
            g.and(&le, &ge)
        }
        _ => return Err(format!("unsupported_operator:{op}")),
    };
    if ["gt", "lt", "gte", "lte", "eq"].contains(&op) {
        Ok(Signal {
            value,
            valid,
            boolean: true,
        })
    } else {
        Ok(numeric(g, value, valid))
    }
}
