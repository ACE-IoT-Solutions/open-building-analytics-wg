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

pub(super) fn empty(contract: &Contract, capacity: usize) -> BTreeMap<String, Vec<Option<f64>>> {
    let mut result: BTreeMap<String, Vec<Option<f64>>> = BASE_KEYS
        .iter()
        .filter(|key| **key != "transitionCount" || contract.number == 28)
        .map(|key| ((*key).to_owned(), Vec::with_capacity(capacity)))
        .collect();
    for (symbol, definition) in &contract.operands {
        if matches!(
            definition["stage"].as_str(),
            Some("EWMA" | "normalized-EWMA")
        ) {
            result.insert(averaged_name(symbol).into(), Vec::with_capacity(capacity));
        }
    }
    result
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

pub(super) fn push(out: &mut BTreeMap<String, Vec<Option<f64>>>, row: RowDiagnostics<'_>) {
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
    for (key, value) in BASE_KEYS.iter().zip(values) {
        if let Some(series) = out.get_mut(*key) {
            series.push(value);
        }
    }
    for (symbol, value) in row.banks {
        out.get_mut(averaged_name(symbol)).unwrap().push(*value);
    }
}
