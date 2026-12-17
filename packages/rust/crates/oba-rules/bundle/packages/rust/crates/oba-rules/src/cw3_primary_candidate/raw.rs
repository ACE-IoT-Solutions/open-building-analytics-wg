//! PRIVATE f64 scientific predicates after explicit source-unit conversion.
//! No dataframe, coercion, supplied fault state or public ingress implementation.
use super::physical::Evidence;
const WATER: &str = "supply_condenser_water_temperature";
const WET: &str = "weather_service_air_wet_bulb_temperature";
const FANS: [&str; 2] = ["cooling_tower_fan_command", "supply_fan_command"];

#[derive(Clone, Copy)]
pub(crate) enum Rule {
    Approach,
    FanExcess,
    Optimization,
}
impl Rule {
    pub(crate) fn from_source_id(id: &str) -> Option<Self> {
        match id {
            "CW-APR-1" => Some(Self::Approach),
            "CW-FAN-1" => Some(Self::FanExcess),
            "CW-OPT-1" => Some(Self::Optimization),
            _ => None,
        }
    }
}
pub(crate) struct Parameters {
    pub approach_max: f64,
    pub cw_approach: f64,
    pub excess_beyond_approach: f64,
    pub cw_slack: f64,
}
impl Default for Parameters {
    fn default() -> Self {
        Self {
            approach_max: 4.444444,
            cw_approach: 3.888889,
            excess_beyond_approach: 2.777778,
            cw_slack: 1.111111,
        }
    }
}
fn column<'a>(input: &'a Evidence, name: &str) -> Option<&'a [Option<f64>]> {
    input
        .columns
        .iter()
        .find(|(key, _)| key == name)
        .map(|(_, values)| values.as_slice())
}
fn known(value: &Option<f64>) -> bool {
    value.is_some_and(|value| !value.is_nan())
}

/// Input rows/column lengths/unique role bindings are validated by the owning
/// scientific input constructor. IEEE intermediates are not resanitized as input.
pub(crate) fn evaluate(rule: Rule, input: &Evidence, params: &Parameters) -> Vec<bool> {
    let Some(water) = column(input, WATER) else {
        return vec![false; input.rows];
    };
    let Some(wet) = column(input, WET) else {
        return vec![false; input.rows];
    };
    if !wet.iter().any(known) {
        return vec![false; input.rows];
    }
    if matches!(rule, Rule::Optimization) {
        let target: Vec<Option<f64>> = wet
            .iter()
            .map(|value| value.map(|value| (value + params.cw_approach) - params.cw_slack))
            .collect();
        return water
            .iter()
            .zip(target)
            .map(|(water, target)| match (water, target) {
                (Some(water), Some(target)) => *water < target,
                _ => false,
            })
            .collect();
    }
    let Some(fan) = FANS
        .iter()
        .find_map(|name| column(input, name).filter(|column| column.iter().any(known)))
    else {
        return vec![false; input.rows];
    };
    let limit = match rule {
        Rule::Approach => params.approach_max,
        Rule::FanExcess => params.cw_approach + params.excess_beyond_approach,
        Rule::Optimization => unreachable!(),
    };
    // Eager subtraction for ALL rows precedes fan masking; FAN intentionally
    // compares this difference with approach+excess, unlike its SQL variant.
    let difference: Vec<Option<f64>> = water
        .iter()
        .zip(wet)
        .map(|(water, wet)| water.zip(*wet).map(|(water, wet)| water - wet))
        .collect();
    difference
        .into_iter()
        .zip(fan)
        .map(|(difference, fan)| {
            difference.is_some_and(|value| value > limit) && fan.is_some_and(|value| value > 0.5)
        })
        .collect()
}
