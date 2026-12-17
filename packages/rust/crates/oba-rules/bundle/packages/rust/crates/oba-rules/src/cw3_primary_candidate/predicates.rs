//! PRIVATE raw primary CW3 predicates, separate from SQL aggregate variants.
//! Source cookbook_catalog.py1956–2025; no supplied fault/confirmation input.
use super::{
    arithmetic,
    frame::{Frame, Series},
    numeric::{self, Column, Dtype, Number},
    parameter_float,
    scalar::{Cell, Kind},
};

pub(super) const WATER: &str = "supply_condenser_water_temperature";
pub(super) const WETBULB: &str = "weather_service_air_wet_bulb_temperature";
const FANS: [&str; 2] = ["cooling_tower_fan_command", "supply_fan_command"];

pub(super) struct Mask {
    pub values: Vec<Option<bool>>,
    pub nullable: bool,
}

#[derive(Debug)]
pub(super) enum Error {
    Numeric(numeric::Error),
    Arithmetic(arithmetic::Error),
    Parameter(parameter_float::Error),
    RawTextArithmetic,
    /// DataFrame-valued duplicate labels need their own source operations.
    UnimplementedDuplicate,
    UnimplementedObject,
    RuleIdentity,
}

fn column<'a>(frame: &'a Frame, role: &str) -> Result<Option<&'a Series>, Error> {
    let columns = frame.named(role);
    match columns.as_slice() {
        [] => Ok(None),
        [series] => Ok(Some(series)),
        _ => Err(Error::UnimplementedDuplicate),
    }
}

fn number(parameters: &[(String, Cell)], key: &str, default: f64) -> Result<f64, Error> {
    let Some((_, cell)) = parameters.iter().find(|(name, _)| name == key) else {
        return Ok(default);
    };
    if matches!(cell.kind, Kind::None) {
        return Ok(default);
    }
    match parameter_float::convert(&cell.kind) {
        Ok(number) => Ok(number),
        Err(parameter_float::Error::Type | parameter_float::Error::Value) => Ok(default),
        Err(error) => Err(Error::Parameter(error)),
    }
}

fn false_mask(frame: &Frame) -> Mask {
    Mask {
        values: vec![Some(false); frame.index["values"].as_array().expect("owned index").len()],
        nullable: false,
    }
}

fn numeric(series: &Series) -> Result<Column, Error> {
    Column::from_series(series).map_err(Error::Numeric)
}

fn raw_numeric(series: &Series) -> Result<Column, Error> {
    if !matches!(series.dtype.as_str(), "object" | "str" | "string") {
        return numeric(series);
    }
    let values = series
        .values
        .iter()
        .map(|cell| {
            let value = match &cell.kind {
                Kind::Text(_) => return Err(Error::RawTextArithmetic),
                Kind::None | Kind::PandasNa | Kind::Nat => f64::NAN,
                Kind::Other(_) => return Err(Error::UnimplementedObject),
                other => parameter_float::convert(other).map_err(Error::Parameter)?,
            };
            Ok(Some(Number::Float(value)))
        })
        .collect::<Result<Vec<_>, Error>>()?;
    Ok(Column {
        dtype: Dtype::Float(64),
        nullable: false,
        values,
    })
}

fn full_fan(frame: &Frame) -> Result<Vec<bool>, Error> {
    for role in FANS {
        let Some(series) = column(frame, role)? else {
            continue;
        };
        if !series.values.iter().any(|cell| !cell.missing()) {
            continue;
        }
        let numeric = numeric(series)?;
        // norm_cmd's explicit fraction path astype(float) before fillna(0).
        return Ok(numeric
            .values
            .iter()
            .map(|value| {
                let numeric = value.as_ref().map_or(f64::NAN, arithmetic::as_float);
                numeric > 0.5
            })
            .collect());
    }
    Ok(false_mask(frame)
        .values
        .into_iter()
        .map(|_| false)
        .collect())
}

fn and(left: Option<bool>, right: Option<bool>) -> Option<bool> {
    match (left, right) {
        (Some(false), _) | (_, Some(false)) => Some(false),
        (Some(true), Some(true)) => Some(true),
        _ => None,
    }
}

pub(super) fn raw(rule: &str, frame: &Frame, parameters: &[(String, Cell)]) -> Result<Mask, Error> {
    if !matches!(rule, "CW-APR-1" | "CW-FAN-1" | "CW-OPT-1") {
        return Err(Error::RuleIdentity);
    }
    let Some(water) = column(frame, WATER)? else {
        return Ok(false_mask(frame));
    };
    let Some(wetbulb) = column(frame, WETBULB)? else {
        return Ok(false_mask(frame));
    };
    if !wetbulb.values.iter().any(|cell| !cell.missing()) {
        return Ok(false_mask(frame));
    }
    let (comparison, nullable, fan) = if rule == "CW-OPT-1" {
        let approach = number(parameters, "cw_approach", 3.888889)?;
        let slack = number(parameters, "cw_slack", 1.111111)?;
        let water_numeric = numeric(water)?;
        let target = raw_numeric(wetbulb)?;
        let target = arithmetic::with_float(&target, approach, true);
        let target = arithmetic::with_float(&target, slack, false);
        let comparison = pairwise_less(&water_numeric, &target);
        (comparison, water_numeric.nullable || target.nullable, None)
    } else {
        let mut any_fan = false;
        for role in FANS {
            if let Some(series) = column(frame, role)? {
                any_fan |= series.values.iter().any(|cell| !cell.missing());
                if any_fan {
                    break;
                }
            }
        }
        if !any_fan {
            return Ok(false_mask(frame));
        }
        let limit = if rule == "CW-APR-1" {
            number(parameters, "approach_max", 4.444444)?
        } else {
            number(parameters, "cw_approach", 3.888889)?
                + number(parameters, "excess_beyond_approach", 2.777778)?
        };
        let water_numeric = numeric(water)?;
        let wetbulb_numeric = numeric(wetbulb)?;
        let difference =
            arithmetic::subtract(&water_numeric, &wetbulb_numeric).map_err(Error::Arithmetic)?;
        let fan = full_fan(frame)?;
        (
            arithmetic::compare_float(&difference, limit, true),
            difference.nullable,
            Some(fan),
        )
    };
    let values = comparison
        .into_iter()
        .enumerate()
        .map(|(index, compared)| {
            let present = !water.values[index].missing() && !wetbulb.values[index].missing();
            let present = present && fan.as_ref().is_none_or(|fan| fan[index]);
            and(Some(present), compared)
        })
        .collect();
    Ok(Mask { values, nullable })
}

fn pairwise_less(left: &Column, right: &Column) -> Vec<Option<bool>> {
    debug_assert_eq!(left.values.len(), right.values.len());
    left.values
        .iter()
        .zip(&right.values)
        .map(|(left, right)| match (left, right) {
            (Some(left), Some(right)) => {
                Some(arithmetic::as_float(left) < arithmetic::as_float(right))
            }
            _ => None,
        })
        .collect()
}
