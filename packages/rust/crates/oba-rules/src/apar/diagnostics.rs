//! Numeric stage observations, not an alternate numerical execution envelope.

use super::{context::Context, contract::Contract};
use std::collections::BTreeMap;

pub(super) const BASE_KEYS: &[&str] = &[
    "mode",
    "occupied",
    "occupancyElapsedSeconds",
    "modeElapsedSeconds",
    "knownContextElapsedSeconds",
    "trueElapsedSeconds",
    "transitionCount",
    "inputEligibility",
    "normalizedHeatingCommand",
    "normalizedCoolingCommand",
    "normalizedMixingCommand",
    "unrepresentableArithmetic",
];

pub(super) fn averaged_name(symbol: &str) -> &'static str {
    match symbol {
        "S" => "averagedSupplyAirTemperature",
        "SP" => "averagedSupplyAirTemperatureSetpoint",
        "M" => "averagedMixedAirTemperature",
        "R" => "averagedReturnAirTemperature",
        "O" => "averagedOutdoorAirTemperature",
        "h" => "averagedHeatingCommand",
        "c" => "averagedCoolingCommand",
        "d" => "averagedMixingCommand",
        _ => unreachable!("Validated APAR bank symbol"),
    }
}

/// Resolve diagnostic destinations once per fresh fold. Positional appends avoid
/// repeated string-tree searches while retaining every original diagnostic cell.
pub(super) struct Diagnostics {
    base: Vec<(usize, &'static str, Vec<Option<f64>>)>,
    banks: Vec<(&'static str, Vec<Option<f64>>)>,
}
impl Diagnostics {
    pub fn new(contract: &Contract, capacity: usize) -> Self {
        Self {
            base: BASE_KEYS
                .iter()
                .enumerate()
                .filter(|(_, key)| **key != "transitionCount" || contract.number == 28)
                .map(|(index, key)| (index, *key, Vec::with_capacity(capacity)))
                .collect(),
            banks: contract
                .operands
                .iter()
                .filter(|(_, definition)| {
                    matches!(
                        definition["stage"].as_str(),
                        Some("EWMA" | "normalized-EWMA")
                    )
                })
                .map(|(symbol, _)| (averaged_name(symbol), Vec::with_capacity(capacity)))
                .collect(),
        }
    }

    pub fn finish(self) -> BTreeMap<String, Vec<Option<f64>>> {
        self.base
            .into_iter()
            .map(|(_, key, values)| (key, values))
            .chain(self.banks)
            .map(|(key, values)| (key.to_owned(), values))
            .collect()
    }
}

pub(super) struct RowDiagnostics<'a> {
    pub context: &'a Context,
    pub clocks: [Option<f64>; 3],
    pub true_elapsed: Option<f64>,
    pub count: Option<f64>,
    pub eligible: Option<bool>,
    pub arithmetic: bool,
    pub banks: &'a BTreeMap<String, Option<f64>>,
}

pub(super) fn push(out: &mut Diagnostics, row: RowDiagnostics<'_>) {
    let boolean = |value: bool| if value { 1.0 } else { 0.0 };
    let values = [
        row.context.mode.map(f64::from),
        row.context.occupied.map(boolean),
        row.clocks[0],
        row.clocks[1],
        row.clocks[2],
        row.true_elapsed,
        row.count,
        row.eligible.map(boolean),
        row.context.normalized[0],
        row.context.normalized[1],
        row.context.normalized[2],
        Some(boolean(row.arithmetic)),
    ];
    for (index, _, series) in &mut out.base {
        series.push(values[*index]);
    }
    // Both sequences follow the same sorted operand symbols from this contract.
    for ((_, series), value) in out.banks.iter_mut().zip(row.banks.values()) {
        series.push(*value);
    }
}
