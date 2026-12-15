//! Immutable numerical transport; no contract, fold state or result is retained.
use super::{
    contract::Contract,
    engine,
    types::{numeric, Observation},
    AparError, AparInput,
};
use serde_json::Value;
use std::collections::BTreeMap;

/// Owned APAR input with identical finite numerical cells decoded once.
///
/// Original typed observations remain private and immutable. Every evaluation
/// resolves the current rule, parameters and binding and validates those original
/// observations before running the same complete native fold. No results,
/// parameter resolution, bank state or context classification are cached.
#[derive(Debug)]
pub struct PreparedAparInput {
    original: AparInput,
    columns: BTreeMap<String, Vec<Option<f64>>>,
}
impl PreparedAparInput {
    /// Capture ownership and decode cells using the ordinary APAR numeric policy.
    ///
    /// Construction does not assess validity or evaluate any rule. Typed clock,
    /// shape, identity and binding errors remain evaluation-time errors in the
    /// same priority order as the raw API.
    pub fn new(input: AparInput) -> Self {
        let columns = input
            .columns
            .iter()
            .map(|(name, cells)| (name.clone(), cells.iter().map(numeric).collect()))
            .collect();
        Self {
            original: input,
            columns,
        }
    }

    /// Evaluate all observations with fresh parameters and an explicit binding.
    pub fn evaluate(
        &self,
        id: &str,
        overrides: &BTreeMap<String, Value>,
        apar_binding: &Value,
    ) -> Result<crate::RuleOutput, AparError> {
        let contract = Contract::resolve(id, overrides, apar_binding)?;
        let times = contract.validate_input(&self.original)?;
        Ok(engine::evaluate(&contract, self, times))
    }
}
impl Observation for PreparedAparInput {
    fn value(&self, column: &str, row: usize) -> Option<f64> {
        self.columns
            .get(column)
            .and_then(|values| values.get(row))
            .copied()
            .flatten()
    }
}
