//! Stateful APAR batch fold with independent banks and concurrent clocks.

use super::{
    context::{classify, normalize, Evidence},
    contract::Contract,
    diagnostics::{self, RowDiagnostics},
    math::MathError,
    predicates::{self, Operands},
    summary::summarize,
    types::Observation,
};
use crate::{RuleOutput, Timeline};
use std::collections::{BTreeMap, VecDeque};

struct State {
    occupied_since: Option<f64>,
    mode_since: Option<f64>,
    known_since: Option<f64>,
    last_mode: Option<u8>,
    true_since: Option<f64>,
    changes: VecDeque<f64>,
    banks: BTreeMap<String, Option<f64>>,
}

impl State {
    fn new(contract: &Contract) -> Self {
        Self {
            occupied_since: None,
            mode_since: None,
            known_since: None,
            last_mode: None,
            true_since: None,
            changes: VecDeque::new(),
            banks: contract
                .operands
                .iter()
                .filter(|(_, definition)| {
                    matches!(
                        definition["stage"].as_str(),
                        Some("EWMA" | "normalized-EWMA")
                    )
                })
                .map(|(symbol, _)| (symbol.clone(), None))
                .collect(),
        }
    }

    fn clear_mode(&mut self) {
        self.mode_since = None;
        self.known_since = None;
        self.last_mode = None;
        self.true_since = None;
        self.changes.clear();
        self.clear_banks();
    }

    fn clear_banks(&mut self) {
        for value in self.banks.values_mut() {
            *value = None;
        }
    }

    fn clear_all(&mut self) {
        self.occupied_since = None;
        self.clear_mode();
    }

    fn update_bank(&mut self, symbol: &str, value: Evidence, weight: f64) -> bool {
        let slot = self.banks.get_mut(symbol).unwrap();
        let Some(current) = value.value() else {
            *slot = None;
            return false;
        };
        let Some(previous) = *slot else {
            *slot = Some(current);
            return false;
        };
        let current_term = weight * current;
        let previous_term = (1.0 - weight) * previous;
        let filtered = current_term + previous_term;
        if !current_term.is_finite() || !previous_term.is_finite() || !filtered.is_finite() {
            *slot = None;
            true
        } else {
            *slot = Some(filtered);
            false
        }
    }
}

pub(super) fn evaluate(
    contract: &Contract,
    input: &impl Observation,
    times: Vec<f64>,
) -> RuleOutput {
    let mut state = State::new(contract);
    let mut raw = Vec::with_capacity(times.len());
    let mut confirmed = Vec::with_capacity(times.len());
    let mut active = Vec::with_capacity(times.len());
    let mut reasons = Vec::with_capacity(times.len());
    let mut output_diagnostics = diagnostics::empty(contract);
    let weight = contract
        .parameters
        .get("smoothingWeight")
        .copied()
        .unwrap_or(1.0);
    let mut operand_values = Vec::with_capacity(contract.operands.len());
    for (row, now) in times.iter().copied().enumerate() {
        if row > 0 && now - times[row - 1] != 60.0 {
            state.clear_all();
        }
        let context = classify(input, &contract.binding, row);
        if context.occupied != Some(true) {
            state.clear_all();
        } else {
            state.occupied_since.get_or_insert(now);
            if let Some(mode) = context.mode {
                state.known_since.get_or_insert(now);
                if state.last_mode != Some(mode) {
                    if state.last_mode.is_some() {
                        state.changes.push_back(now);
                    }
                    state.mode_since = Some(now);
                    state.true_since = None;
                    state.clear_banks();
                }
                state.last_mode = Some(mode);
            } else {
                state.clear_mode();
            }
        }
        while state
            .changes
            .front()
            .is_some_and(|time| *time <= now - 3600.0)
        {
            state.changes.pop_front();
        }
        let clocks = [
            state.occupied_since.map(|start| now - start),
            state.mode_since.map(|start| now - start),
            state.known_since.map(|start| now - start),
        ];
        let count = if contract.number == 28 && clocks[2].is_some_and(|elapsed| elapsed >= 3600.0) {
            Some(state.changes.len() as f64)
        } else {
            None
        };
        let predicate_commands = normalize(input, &contract.binding.commands, row);
        operand_values.clear();
        let mut missing = false;
        let mut invalid = false;
        let mut arithmetic = false;
        for (symbol, definition) in &contract.operands {
            match definition["stage"].as_str().unwrap() {
                "parameter" => {
                    operand_values.push((
                        symbol.as_str(),
                        contract.parameters[definition["parameter"].as_str().unwrap()],
                    ));
                }
                "left-open-known-hour-count" => {
                    if let Some(count) = count {
                        operand_values.push((symbol.as_str(), count));
                    }
                }
                "current-setting" => {
                    if let Some(value) = input.value(definition["role"].as_str().unwrap(), row) {
                        operand_values.push((symbol.as_str(), value));
                    } else {
                        missing = true;
                    }
                }
                stage => {
                    if context.mode.is_none() || context.occupied != Some(true) {
                        continue;
                    }
                    let value = if stage == "normalized-EWMA" {
                        predicate_commands[match symbol.as_str() {
                            "h" => 0,
                            "c" => 1,
                            _ => 2,
                        }]
                    } else {
                        input
                            .value(definition["role"].as_str().unwrap(), row)
                            .map_or(Evidence::Missing, Evidence::Known)
                    };
                    match value {
                        Evidence::Missing => missing = true,
                        Evidence::Invalid => invalid = true,
                        _ => (),
                    }
                    arithmetic |= state.update_bank(symbol, value, weight);
                    if let Some(value) = state.banks[symbol] {
                        operand_values.push((symbol.as_str(), value));
                    }
                }
            }
        }
        let operands = Operands(operand_values.as_slice());
        let eligible = match predicates::eligible(contract.number, &operands) {
            Ok(value) => Some(value),
            Err(MathError::Unrepresentable) => {
                arithmetic = true;
                None
            }
            Err(_) => None,
        };
        let is_active = context.occupied == Some(true)
            && context
                .mode
                .is_none_or(|mode| contract.modes.contains(&mode));
        let mut reason = if context.occupied.is_none() {
            Some("unknown_occupancy")
        } else if context.occupied == Some(false) {
            Some("unoccupied")
        } else if context.mode.is_none() {
            Some("unknown_context")
        } else if !is_active {
            Some("unsupported_operating_mode")
        } else if arithmetic {
            Some("unrepresentable_arithmetic")
        } else if missing {
            Some("missing_required_input")
        } else if invalid || eligible == Some(false) {
            Some("input_ineligible")
        } else if eligible.is_none() {
            Some("missing_required_input")
        } else if clocks[0].unwrap() < contract.parameters["occupancyDelaySeconds"] {
            Some("occupancy_delay")
        } else if contract.number == 28 && count.is_none() {
            Some("transition_window_warmup")
        } else if contract.number != 28
            && clocks[1].unwrap() < contract.parameters["modeDelaySeconds"]
        {
            Some("mode_delay")
        } else {
            None
        };
        let value = if reason.is_none() {
            match predicates::evaluate(contract.number, &operands) {
                Ok(value) => Some(value),
                Err(MathError::Unrepresentable) => {
                    arithmetic = true;
                    reason = Some("unrepresentable_arithmetic");
                    None
                }
                Err(_) => {
                    reason = Some("missing_required_input");
                    None
                }
            }
        } else {
            None
        };
        let mut true_elapsed = None;
        let confirmation = if contract.number == 28 {
            state.true_since = None;
            value
        } else {
            match value {
                Some(true) => {
                    let start = state.true_since.get_or_insert(now);
                    let elapsed = now - *start;
                    true_elapsed = Some(elapsed);
                    Some(elapsed >= contract.parameters["ruleDelaySeconds"])
                }
                Some(false) => {
                    state.true_since = None;
                    true_elapsed = Some(0.0);
                    Some(false)
                }
                None => {
                    state.true_since = None;
                    None
                }
            }
        };
        raw.push(value);
        confirmed.push(confirmation);
        active.push(is_active);
        reasons.push(reason);
        diagnostics::push(
            &mut output_diagnostics,
            RowDiagnostics {
                context: &context,
                clocks,
                true_elapsed,
                count,
                eligible,
                arithmetic,
                banks: &state.banks,
            },
        );
    }
    let summary = summarize(&times, &active, &raw, &confirmed, &reasons);
    RuleOutput {
        timeline: Timeline {
            timestamps: times,
            raw: raw.clone(),
            confirmed: confirmed.clone(),
        },
        raw,
        confirmed,
        diagnostics: output_diagnostics,
        summary,
        profile_id: None,
        source_summary: None,
        source_execution: None,
    }
}
