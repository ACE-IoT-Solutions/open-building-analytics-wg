//! Handwritten APAR batch kernels with an explicit qualified binding.

#[cfg(test)]
mod arithmetic_controls;
mod binding;
mod context;
mod contract;
mod diagnostics;
mod engine;
#[cfg(test)]
mod frozen_controls;
mod math;
mod predicates;
mod prepared;
mod summary;
pub mod transport;
mod types;

pub use prepared::PreparedAparInput;
use serde_json::Value;
use std::collections::BTreeMap;
pub use types::{AparError, AparInput};

/// Evaluate a trusted APAR definition with an explicit qualified binding.
///
/// APAR is a separate batch policy. The generic unbound/streaming entrypoints
/// cannot infer its equipment identity, occupancy or context provenance.
pub fn evaluate(
    id: &str,
    input: &AparInput,
    overrides: &BTreeMap<String, Value>,
    apar_binding: &Value,
) -> Result<crate::RuleOutput, AparError> {
    let contract = contract::Contract::resolve(id, overrides, apar_binding)?;
    let times = contract.validate_input(input)?;
    Ok(engine::evaluate(&contract, input, times))
}

/// Classify one current observation using the frozen derived-context convention.
///
/// Inputs are typed cells, with canonical percentages and a dynamic minimum.
/// The returned object contains mode, normalized h/c/d and the context reason.
pub fn classify_context(
    occupied: Value,
    heating: Value,
    cooling: Value,
    mixing: Value,
    minimum: Value,
    tolerances: [f64; 3],
) -> Result<Value, AparError> {
    let [h, c, d] = tolerances;
    let raw = serde_json::json!({"classifierId":"oba-apar-context-v1","equipmentId":"primitive","topology":"single-duct-hydronic-ahu","occupancyColumn":"occupied","tolerances":{"heating":h,"cooling":c,"mixing":d},"commands":{},"mode":{"kind":"derived","heatingColumn":"h","coolingColumn":"c","mixingColumn":"d","minimumMixingCommand":{"column":"minimum"}}});
    let binding = binding::Binding::parse(&raw, tolerances)?;
    let input = AparInput {
        timestamps: vec![Value::from(0)],
        columns: BTreeMap::from([
            ("occupied".into(), vec![occupied]),
            ("h".into(), vec![heating]),
            ("c".into(), vec![cooling]),
            ("d".into(), vec![mixing]),
            ("minimum".into(), vec![minimum]),
        ]),
    };
    let result = context::classify(&input, &binding, 0);
    let mut normalized = serde_json::Map::new();
    if result.mode.is_some() {
        for (name, value) in ["h", "c", "d"].iter().zip(result.normalized) {
            if let Some(value) = value {
                normalized.insert((*name).into(), Value::from(value));
            }
        }
    }
    Ok(serde_json::json!({"mode":result.mode,"normalized":normalized,"reason":result.reason}))
}
