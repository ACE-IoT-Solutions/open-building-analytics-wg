//! Closed root-parameter elaboration; no equation or fault-expression interpreter.
use cdl_model::{Annotation, Assignment, DataType, Document, Meta, ParameterDecl, Units, Value};
use serde_json::Value as Json;
use std::collections::BTreeMap;

fn units(unit: &str) -> Units {
    let suffix = match unit {
        "Pa" => "PA",
        "°C" | "degC" => "DEG_C",
        "K" => "K",
        "m³/s" | "m3/s" => "M3-PER-SEC",
        "%" => "PERCENT",
        "s" => "SEC",
        "1" => "UNITLESS",
        other => panic!("Unsupported M1 unit {other}"),
    };
    Units {
        unit: Some(format!("http://qudt.org/vocab/unit/{suffix}")),
        ..Units::default()
    }
}
pub fn declare(document: &mut Document, case: &Json) {
    let class = document
        .library
        .classes
        .get_mut(&document.root.class)
        .unwrap();
    for connector in class.inputs.iter_mut().chain(&mut class.outputs) {
        let name = connector.name.as_str();
        let role = name
            .strip_prefix("held_")
            .or_else(|| name.strip_prefix("processed_"))
            .unwrap_or(name);
        let unit = if name.starts_with("valid_") || connector.data_type == DataType::Boolean {
            "1"
        } else if let Some(role) = case["card"]["roles"]["required"]
            .as_array()
            .unwrap()
            .iter()
            .find(|r| r["name"] == role)
        {
            role["unit"].as_str().unwrap()
        } else if name == "extra_temperatureSeparation" {
            "K"
        } else if [
            "extra_estimatedOutdoorAirFraction",
            "extra_minimumOutdoorAirFraction",
        ]
        .contains(&name)
        {
            "%"
        } else if name == "processedPressure" {
            "Pa"
        } else if name.contains("timestamp")
            || name.ends_with("Age")
            || name.ends_with("Seconds")
            || name == "elapsed_step"
        {
            "s"
        } else {
            "1"
        };
        connector.units = units(unit);
    }
    for parameter in case["card"]["parameters"].as_array().unwrap() {
        let name = parameter["name"].as_str().unwrap();
        class.parameters.push(ParameterDecl {
            name: name.into(),
            data_type: DataType::Real,
            default: Some(Value::Real(parameter["default"].as_f64().unwrap())),
            units: units(parameter["unit"].as_str().unwrap()),
            min: parameter["min"].as_f64().map(Value::Real),
            max: parameter["max"].as_f64().map(Value::Real),
            dimensions: vec![],
            meta: Meta {
                description: parameter["description"].as_str().map(String::from),
                ..Meta::default()
            },
        });
        document.root.assignments.push(Assignment {
            name: name.into(),
            value: Value::Real(case["params"][name].as_f64().unwrap()),
            meta: Meta::default(),
        });
    }
    // Direct exported-graph rebinding is deliberately limited to the scalar demo.
    // Every CLI override rebuilds graph shape and event projection from the same mapping.
    for (name, value) in case["params"].as_object().unwrap() {
        if name != "pressureError" {
            class.meta.annotations.insert(
                format!("urn:oba:cdl:profileParameter:{name}"),
                Annotation::Real(value.as_f64().unwrap()),
            );
        }
    }
}
pub fn elaborate(semantic: &Document) -> Result<Document, String> {
    let mut document = semantic.clone();
    let class = &document.library.classes[&document.root.class];
    let mut values = BTreeMap::new();
    for declaration in &class.parameters {
        let Some(Value::Real(default)) = declaration.default else {
            return Err(format!("invalid_parameter_default: {}", declaration.name));
        };
        values.insert(declaration.name.clone(), default);
    }
    let mut seen = std::collections::BTreeSet::new();
    for binding in &document.root.assignments {
        if !values.contains_key(&binding.name) || !seen.insert(&binding.name) {
            return Err(format!("unknown_or_duplicate_parameter: {}", binding.name));
        }
        let Value::Real(value) = binding.value else {
            return Err(format!("invalid_parameter: {}", binding.name));
        };
        values.insert(binding.name.clone(), value);
    }
    for declaration in &class.parameters {
        let value = values[&declaration.name];
        if !value.is_finite()
            || matches!(declaration.min, Some(Value::Real(min)) if value < min)
            || matches!(declaration.max, Some(Value::Real(max)) if value > max)
        {
            return Err(format!("parameter_out_of_bounds: {}", declaration.name));
        }
    }
    for (key, expected) in &class.meta.annotations {
        if let Some(name) = key.strip_prefix("urn:oba:cdl:profileParameter:") {
            if let Annotation::Real(expected) = expected {
                if values.get(name) != Some(expected) {
                    return Err(format!("profile_requires_rebuild: {name}"));
                }
            }
        }
    }
    let prefix = format!("{}.", document.root.name);
    let class = document
        .library
        .classes
        .get_mut(&document.root.class)
        .unwrap();
    for child in &mut class.body.as_mut().unwrap().instances {
        for binding in &mut child.assignments {
            if let Value::Expr(reference) = &binding.value {
                let name = reference
                    .strip_prefix(&prefix)
                    .ok_or_else(|| format!("unsupported_parameter_reference: {reference}"))?;
                let value = values
                    .get(name)
                    .ok_or_else(|| format!("unknown_parameter_reference: {reference}"))?;
                binding.value = Value::Real(*value);
            }
        }
    }
    Ok(document)
}
