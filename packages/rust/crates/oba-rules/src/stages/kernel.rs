use super::{Operands, Plan};
use std::collections::BTreeSet;

/// Handwritten native predicate and optional computed diagnostics; never executes card ASTs.
pub trait Kernel {
    /// Assess normalized current and independently processed operands.
    fn evaluate(&mut self, operands: &Operands<'_>) -> Option<bool>;
    /// Stable diagnostic names, compiled once into the output series.
    fn diagnostic_names(&self) -> &'static [&'static str] {
        &[]
    }
    /// Clear row-local evidence, including rows blocked by basic assessment gates.
    fn clear_diagnostics(&mut self) {}
    /// Read one computed value without allocating a row container.
    fn diagnostic_value(&self, _index: usize) -> Option<f64> {
        None
    }
}
impl<F: FnMut(&Operands<'_>) -> Option<bool>> Kernel for F {
    fn evaluate(&mut self, operands: &Operands<'_>) -> Option<bool> {
        self(operands)
    }
}
pub(super) fn validate(plan: &Plan, names: &[&str]) -> Result<(), String> {
    let mut used: BTreeSet<_> = plan
        .config
        .windows
        .iter()
        .map(|window| window.diagnostic.as_str())
        .collect();
    used.extend(["modeSuppressed", "testModeActive"]);
    for name in names {
        if name.is_empty() || !used.insert(name) {
            return Err(format!("Invalid or duplicate kernel diagnostic: {name}"));
        }
    }
    Ok(())
}
