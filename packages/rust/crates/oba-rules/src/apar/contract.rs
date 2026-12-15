//! Trusted metadata selects handwritten kernels and declared scalar boundaries.

use super::{
    binding::{Binding, Endpoint, ModeSource},
    types::{numeric, pointer, AparError, AparInput},
};
use serde_json::Value;
use std::{
    collections::{BTreeMap, BTreeSet},
    sync::OnceLock,
};

pub(super) struct Contract {
    pub number: u8,
    pub modes: Vec<u8>,
    pub parameters: BTreeMap<String, f64>,
    pub operands: BTreeMap<String, Value>,
    pub binding: Binding,
}

impl Contract {
    pub fn resolve(
        id: &str,
        overrides: &BTreeMap<String, Value>,
        binding: &Value,
    ) -> Result<Self, AparError> {
        crate::require_native(id).map_err(|message| {
            AparError::new(
                if message.starts_with("not_implemented:") {
                    "not_implemented"
                } else {
                    "unknown_rule"
                },
                "/ruleId",
                &message,
            )
        })?;
        static REGISTRY: OnceLock<Value> = OnceLock::new();
        let registry = REGISTRY.get_or_init(|| {
            serde_json::from_str(include_str!("../../bundle/spec/apar/registry.json"))
                .expect("Validated APAR metadata")
        });
        let rule = registry["rules"]
            .as_array()
            .unwrap()
            .iter()
            .find(|row| row["cardId"].as_str() == Some(id))
            .ok_or_else(|| AparError::new("unknown_rule", "/ruleId", "Unknown APAR rule"))?;
        let card = crate::metadata_ref()
            .iter()
            .find(|card| card["id"] == id)
            .ok_or_else(|| {
                AparError::new("unknown_rule", "/ruleId", "APAR metadata is unavailable")
            })?;
        let number = rule["ruleNumber"].as_u64().unwrap() as u8;
        if card["pipeline"]["apar"]["policyId"] != "oba-apar-table-v1"
            || card["pipeline"]["apar"]["ruleNumber"].as_u64() != Some(u64::from(number))
        {
            return Err(AparError::config(
                "/ruleId",
                "Trusted APAR identities disagree",
            ));
        }
        let definitions = card["parameters"].as_array().unwrap();
        let mut parameters = BTreeMap::new();
        for definition in definitions {
            let name = definition["name"].as_str().unwrap();
            let value = overrides.get(name).unwrap_or(&definition["default"]);
            let value = numeric(value)
                .filter(|v| {
                    *v >= definition["min"].as_f64().unwrap()
                        && *v <= definition["max"].as_f64().unwrap()
                })
                .ok_or_else(|| {
                    AparError::config(
                        &pointer("/parameters", name),
                        "Parameter is outside its finite domain",
                    )
                })?;
            parameters.insert(name.to_owned(), value);
        }
        for name in overrides.keys() {
            if !parameters.contains_key(name) {
                return Err(AparError::config(
                    &pointer("/parameters", name),
                    "Unknown parameter",
                ));
            }
        }
        let expected = [
            parameters["heatingTolerance"],
            parameters["coolingTolerance"],
            parameters["damperTolerance"],
        ];
        let binding = Binding::parse(binding, expected)?;
        let operands = rule["operands"]
            .as_object()
            .unwrap()
            .iter()
            .map(|(k, v)| (k.clone(), v.clone()))
            .collect();
        let result = Self {
            number,
            modes: rule["allowedModes"]
                .as_array()
                .unwrap()
                .iter()
                .map(|v| v.as_u64().unwrap() as u8)
                .collect(),
            parameters,
            operands,
            binding,
        };
        result.check_predicate_bindings()?;
        Ok(result)
    }

    fn check_predicate_bindings(&self) -> Result<(), AparError> {
        for operand in self.operands.values() {
            let Some(role) = operand["role"].as_str() else {
                continue;
            };
            if operand["stage"] != "normalized-EWMA" {
                continue;
            }
            let (source, name) = match role {
                "heating_valve_position_command" => {
                    (&self.binding.commands.heating, "heatingColumn")
                }
                "cooling_valve_position_command" => {
                    (&self.binding.commands.cooling, "coolingColumn")
                }
                _ => (&self.binding.commands.mixing, "mixingColumn"),
            };
            if source.as_deref() != Some(role) {
                return Err(AparError::config(
                    &pointer("/commands", name),
                    "Predicate command requires its explicit semantic binding",
                ));
            }
            if name == "mixingColumn" {
                match &self.binding.commands.minimum {
                    Some(Endpoint::Constant(_)) => (),
                    Some(Endpoint::Column(column))
                        if column == "effective_minimum_mixing_command_position" => {}
                    _ => {
                        return Err(AparError::config(
                            "/commands/minimumMixingCommand",
                            "Missing qualified predicate minimum endpoint",
                        ))
                    }
                }
            }
        }
        Ok(())
    }

    pub fn validate_input(&self, input: &AparInput) -> Result<Vec<f64>, AparError> {
        let mut times = Vec::with_capacity(input.timestamps.len());
        for (row, value) in input.timestamps.iter().enumerate() {
            let time = numeric(value)
                .filter(|v| times.last().is_none_or(|previous| *v > *previous))
                .ok_or_else(|| {
                    AparError::new(
                        "invalid_timestamp",
                        &format!("/rows/{row}/timestamp"),
                        "Require finite strictly increasing UTC seconds",
                    )
                })?;
            times.push(time);
        }
        for (name, column) in &input.columns {
            if column.len() != times.len() {
                return Err(AparError::new(
                    "invalid_input",
                    &pointer("/columns", name),
                    "Column length differs from the clock",
                ));
            }
        }
        if let Some(ids) = input.columns.get("equipment_id") {
            if ids
                .iter()
                .any(|id| id.as_str() != Some(&self.binding.equipment))
            {
                return Err(AparError::new(
                    if ids.first().and_then(Value::as_str).is_some_and(|first| {
                        !first.is_empty() && ids.iter().all(|id| id.as_str() == Some(first))
                    }) {
                        "equipment_identity_mismatch"
                    } else {
                        "mixed_equipment"
                    },
                    "/columns/equipment_id",
                    "Every label must exactly match the declared hardware ID",
                ));
            }
        }
        let mut required = BTreeSet::from([self.binding.occupancy.clone()]);
        let mut add_commands = |commands: &super::binding::Commands| {
            for column in [&commands.heating, &commands.cooling, &commands.mixing]
                .into_iter()
                .flatten()
            {
                required.insert(column.clone());
            }
            if let Some(Endpoint::Column(column)) = &commands.minimum {
                required.insert(column.clone());
            }
        };
        add_commands(&self.binding.commands);
        match &self.binding.mode {
            ModeSource::Derived(commands) => add_commands(commands),
            ModeSource::Supplied(column) => {
                required.insert(column.clone());
            }
        }
        for operand in self.operands.values() {
            if matches!(operand["stage"].as_str(), Some("EWMA" | "current-setting")) {
                required.insert(operand["role"].as_str().unwrap().to_owned());
            }
        }
        for column in required {
            if !input.columns.contains_key(&column) {
                return Err(AparError::new(
                    "invalid_input",
                    &pointer("/columns", &column),
                    "Declared input column is absent",
                ));
            }
        }
        Ok(times)
    }
}
