//! Current APAR context is independent of filtered predicate operands.

use super::{
    binding::{Binding, Commands, Endpoint, ModeSource},
    types::Observation,
};

#[derive(Clone, Copy, Debug, PartialEq)]
pub(super) enum Evidence {
    Known(f64),
    Missing,
    Invalid,
}

impl Evidence {
    pub fn value(self) -> Option<f64> {
        match self {
            Self::Known(value) => Some(value),
            _ => None,
        }
    }
}

fn command(input: &impl Observation, column: &Option<String>, row: usize) -> Evidence {
    match column.as_deref().and_then(|name| input.value(name, row)) {
        Some(value) if (0.0..=100.0).contains(&value) => Evidence::Known(value),
        Some(_) => Evidence::Invalid,
        None => Evidence::Missing,
    }
}

fn minimum(input: &impl Observation, endpoint: &Option<Endpoint>, row: usize) -> Evidence {
    let value = match endpoint {
        Some(Endpoint::Constant(value)) => Some(*value),
        Some(Endpoint::Column(column)) => input.value(column, row),
        None => None,
    };
    match value {
        Some(value) if (0.0..100.0).contains(&value) => Evidence::Known(value),
        Some(_) => Evidence::Invalid,
        None => Evidence::Missing,
    }
}

pub(super) fn normalize(input: &impl Observation, source: &Commands, row: usize) -> [Evidence; 3] {
    let h = match command(input, &source.heating, row) {
        Evidence::Known(v) => Evidence::Known(v / 100.0),
        other => other,
    };
    let c = match command(input, &source.cooling, row) {
        Evidence::Known(v) => Evidence::Known(v / 100.0),
        other => other,
    };
    let d = match (
        command(input, &source.mixing, row),
        minimum(input, &source.minimum, row),
    ) {
        (Evidence::Known(value), Evidence::Known(endpoint)) => {
            Evidence::Known((value - endpoint) / (100.0 - endpoint))
        }
        (Evidence::Invalid, _) | (_, Evidence::Invalid) => Evidence::Invalid,
        _ => Evidence::Missing,
    };
    [h, c, d]
}

#[derive(Clone, Debug)]
pub(super) struct Context {
    pub occupied: Option<bool>,
    pub mode: Option<u8>,
    pub normalized: [Option<f64>; 3],
    pub reason: Option<&'static str>,
}

pub(super) fn classify(input: &impl Observation, binding: &Binding, row: usize) -> Context {
    let mut result = Context {
        occupied: None,
        mode: None,
        normalized: [None; 3],
        reason: None,
    };
    result.occupied = match input.value(&binding.occupancy, row) {
        Some(0.0) => {
            result.reason = Some("unoccupied");
            Some(false)
        }
        Some(1.0) => Some(true),
        Some(_) => {
            result.reason = Some("invalid_occupancy");
            None
        }
        None => {
            result.reason = Some("unknown_occupancy");
            None
        }
    };
    if result.occupied != Some(true) {
        return result;
    }
    match &binding.mode {
        ModeSource::Supplied(column) => match input.value(column, row) {
            Some(value) if (1.0..=5.0).contains(&value) && value.fract() == 0.0 => {
                result.mode = Some(value as u8);
                result.normalized = normalize(input, &binding.commands, row).map(Evidence::value);
            }
            Some(_) => result.reason = Some("invalid_mode"),
            None => result.reason = Some("missing_mode"),
        },
        ModeSource::Derived(source) => {
            let values = normalize(input, source, row);
            if values.contains(&Evidence::Invalid) {
                result.reason = Some("invalid_command");
                if minimum(input, &source.minimum, row) == Evidence::Invalid {
                    result.reason = Some("invalid_endpoint");
                }
                return result;
            }
            let [Some(h), Some(c), Some(d)] = values.map(Evidence::value) else {
                result.reason = Some("missing_command");
                if minimum(input, &source.minimum, row) == Evidence::Missing {
                    result.reason = Some("missing_endpoint");
                }
                return result;
            };
            let [eh, ec, ed] = binding.tolerances;
            let mode = if h > eh && d < ed && c < ec {
                1
            } else if h < eh && d > ed && d < 1.0 - ed && c < ec {
                2
            } else if h < eh && d > 1.0 - ed && c > ec {
                3
            } else if h < eh && d < ed && c > ec {
                4
            } else {
                5
            };
            result.mode = Some(mode);
            result.normalized = [Some(h), Some(c), Some(d)];
        }
    }
    result
}
