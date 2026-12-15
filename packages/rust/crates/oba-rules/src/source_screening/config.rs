use super::error::{pointer, Error, Result};
use crate::openfdd_profile::{literals, numeric::Numeric};
use serde_json::Value;
use std::collections::{BTreeMap, BTreeSet};

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) enum Rule {
    Duct,
    Sat,
    Simultaneous,
    Command,
    Damper,
    Valve,
}
impl Rule {
    pub fn lookup(id: &str) -> Result<(Self, Value)> {
        let (rule, text) = match id {
            "openfdd.ahu-ducthi" => (Self::Duct, include_str!("bindings/ahu-ducthi.json")),
            "openfdd.ahu-satdev" => (Self::Sat, include_str!("bindings/ahu-satdev.json")),
            "openfdd.ahu-simul" => (Self::Simultaneous, include_str!("bindings/ahu-simul.json")),
            "openfdd.cmd-1" => (Self::Command, include_str!("bindings/cmd-1.json")),
            "openfdd.dmp-1" => (Self::Damper, include_str!("bindings/dmp-1.json")),
            "openfdd.vlv-1" => (Self::Valve, include_str!("bindings/vlv-1.json")),
            _ => {
                return Err(Error::new(
                    "unknown_rule",
                    "/ruleId",
                    "Unknown exact screening card ID",
                ))
            }
        };
        Ok((rule, serde_json::from_str(text).expect("frozen metadata")))
    }
    pub fn gated(self) -> bool {
        !matches!(self, Self::Duct | Self::Command)
    }
}
pub(crate) struct Config {
    pub rule: Rule,
    pub mapped: BTreeSet<String>,
    pub equipment: String,
    pub parameters: BTreeMap<String, f64>,
    pub confirmation: Numeric,
    pub startup_rows: usize,
}
impl Config {
    pub fn parameter(&self, name: &str) -> f64 {
        self.parameters[name]
    }
    pub(crate) fn resolve_parameters(
        metadata: &Value,
        parameters: Option<&Value>,
    ) -> Result<(BTreeMap<String, f64>, literals::Literal, usize)> {
        let overrides = match parameters {
            None | Some(Value::Null) => BTreeMap::new(),
            Some(Value::Object(map)) => map.iter().map(|(k, v)| (k.clone(), v.clone())).collect(),
            _ => {
                return Err(Error::new(
                    "invalid_parameter",
                    "/params",
                    "Numeric parameter object required",
                ))
            }
        };
        let mut resolved = BTreeMap::new();
        for definition in metadata["parameters"].as_array().unwrap() {
            let name = definition["name"].as_str().unwrap();
            let value = overrides.get(name).unwrap_or(&definition["default"]);
            let number = value
                .as_f64()
                .filter(|v| {
                    v.is_finite()
                        && *v >= definition["min"].as_f64().unwrap()
                        && *v <= definition["max"].as_f64().unwrap()
                })
                .ok_or_else(|| {
                    Error::new(
                        "invalid_parameter",
                        &pointer("/params", name),
                        "Finite binary64 SI override within declared bounds required",
                    )
                })?;
            resolved.insert(name.into(), number);
        }
        for name in overrides.keys() {
            if !resolved.contains_key(name) {
                return Err(Error::new(
                    "invalid_parameter",
                    &pointer("/params", name),
                    "Unknown canonical SI override",
                ));
            }
        }
        let (_, literal) =
            literals::confirmation(resolved["confirmationSeconds"]).map_err(|error| {
                Error::new(
                    "invalid_parameter",
                    "/params/confirmationSeconds",
                    &error.message,
                )
            })?;
        let startup_rows = (600.0 / resolved["pollSeconds"]).ceil().max(1.0) as usize;
        Ok((resolved, literal, startup_rows))
    }
    pub fn resolve(id: &str, parameters: Option<&Value>, binding: &Value) -> Result<Self> {
        let (rule, metadata) = Rule::lookup(id)?;
        let (resolved, literal, startup_rows) = Self::resolve_parameters(&metadata, parameters)?;
        let invalid = |path: &str, message: &str| Error::new("invalid_binding", path, message);
        let object = binding
            .as_object()
            .ok_or_else(|| invalid("/screeningBinding", "Explicit binding object required"))?;
        for name in object.keys() {
            if ![
                "equipmentId",
                "sourceRoleColumns",
                "resolvedProofProvenance",
            ]
            .contains(&name.as_str())
            {
                return Err(invalid(
                    &pointer("/screeningBinding", name),
                    "Unknown binding field",
                ));
            }
        }
        let text = |name: &str| -> Result<String> {
            object
                .get(name)
                .and_then(Value::as_str)
                .filter(|s| !s.trim().is_empty())
                .map(str::to_owned)
                .ok_or_else(|| {
                    invalid(
                        &pointer("/screeningBinding", name),
                        "Explicit nonempty text required",
                    )
                })
        };
        let equipment = text("equipmentId")?;
        text("resolvedProofProvenance")?;
        let mapping = object
            .get("sourceRoleColumns")
            .and_then(Value::as_object)
            .ok_or_else(|| {
                invalid(
                    "/screeningBinding/sourceRoleColumns",
                    "Explicit role mapping required",
                )
            })?;
        let names = |kind: &str| {
            metadata["roles"][kind]
                .as_array()
                .unwrap()
                .iter()
                .map(|role| role["name"].as_str().unwrap().to_owned())
                .collect::<Vec<_>>()
        };
        let required = names("required");
        let allowed: BTreeSet<_> = required.iter().cloned().chain(names("optional")).collect();
        for (role, column) in mapping {
            if !allowed.contains(role) || column.as_str() != Some(role.as_str()) {
                return Err(invalid(
                    &pointer("/screeningBinding/sourceRoleColumns", role),
                    "Only exact declared role identity bindings are supported",
                ));
            }
        }
        for name in &required {
            if !mapping.contains_key(name) {
                return Err(invalid(
                    &pointer("/screeningBinding/sourceRoleColumns", name),
                    "Required role binding missing",
                ));
            }
        }
        Ok(Self {
            rule,
            mapped: mapping.keys().cloned().collect(),
            equipment,
            parameters: resolved,
            confirmation: literal.numeric()?,
            startup_rows,
        })
    }
}
