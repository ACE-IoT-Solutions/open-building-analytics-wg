//! Bind indexed operands and typed parameters once, without metadata AST evaluation.
use super::{
    profile::RuleKind, COOLING_COMMAND, COOLING_ENTERING, COOLING_LEAVING, HEATING_COMMAND,
    HEATING_ENTERING, HEATING_LEAVING, MIXED, OUTDOOR, RETURNED, SUPPLY, SUPPLY_SETPOINT,
};
use crate::{
    rules,
    stages::{self, Operands, Plan},
};
type Predicate = Box<dyn Fn(&Operands<'_>) -> Option<bool>>;
pub(super) enum NativeKernel {
    Temperature(Predicate),
    Fraction(rules::g36::mzvav::fc06::ThermalFraction),
}
impl stages::Kernel for NativeKernel {
    fn evaluate(&mut self, values: &Operands<'_>) -> Option<bool> {
        match self {
            Self::Temperature(f) => f(values),
            Self::Fraction(f) => stages::Kernel::evaluate(f, values),
        }
    }
    fn diagnostic_names(&self) -> &'static [&'static str] {
        match self {
            Self::Temperature(_) => &[],
            Self::Fraction(f) => stages::Kernel::diagnostic_names(f),
        }
    }
    fn clear_diagnostics(&mut self) {
        if let Self::Fraction(f) = self {
            stages::Kernel::clear_diagnostics(f);
        }
    }
    fn diagnostic_value(&self, index: usize) -> Option<f64> {
        match self {
            Self::Temperature(_) => None,
            Self::Fraction(f) => stages::Kernel::diagnostic_value(f, index),
        }
    }
}
pub(super) fn compile(
    kind: RuleKind,
    plan: &Plan,
    get: &impl Fn(&str) -> Result<f64, String>,
) -> Result<NativeKernel, String> {
    use RuleKind::*;
    if matches!(kind, OutdoorFraction) {
        return Ok(NativeKernel::Fraction(
            rules::g36::mzvav::fc06::ThermalFraction::new(
                plan,
                get("minimumTemperatureSeparation")?,
                get("outdoorAirFractionError")?,
            )?,
        ));
    }
    let predicate: Predicate = match kind {
        MixedLow | MixedHigh => {
            let mixed = plan.index(MIXED)?;
            let returned = plan.index(RETURNED)?;
            let outdoor = plan.index(OUTDOOR)?;
            let em = get("mixedAirError")?;
            let er = get("returnAirError")?;
            let eo = get("outdoorAirError")?;
            let low = matches!(kind, MixedLow);
            Box::new(move |v| {
                let args = (
                    v.processed[mixed]?,
                    v.processed[returned]?,
                    v.processed[outdoor]?,
                );
                Some(if low {
                    rules::g36::mzvav::fc02::predicate(args.0, args.1, args.2, em, er, eo)
                } else {
                    rules::g36::mzvav::fc03::predicate(args.0, args.1, args.2, em, er, eo)
                })
            })
        }
        HeatingLow | FreeCoolingPair | CoolingRelative => {
            let supply = plan.index(SUPPLY)?;
            let mixed = plan.index(MIXED)?;
            let es = get("supplyAirError")?;
            let em = get("mixedAirError")?;
            let rise = get("supplyFanTemperatureRise")?;
            Box::new(move |v| {
                let (s, m) = (v.processed[supply]?, v.processed[mixed]?);
                match kind {
                    HeatingLow => Some(rules::g36::mzvav::fc05::predicate(s, m, es, em, rise)),
                    FreeCoolingPair => rules::g36::mzvav::fc08::predicate(s, m, es, em, rise),
                    _ => Some(rules::g36::mzvav::fc12::predicate(s, m, es, em, rise)),
                }
            })
        }
        HeatingFull | CoolingFull => {
            let supply = plan.index(SUPPLY)?;
            let setpoint = plan.index(SUPPLY_SETPOINT)?;
            let cooling = matches!(kind, CoolingFull);
            let command = plan.index(if cooling {
                COOLING_COMMAND
            } else {
                HEATING_COMMAND
            })?;
            let error = get("supplyAirError")?;
            let threshold = get(if cooling {
                "fullCoolingCommand"
            } else {
                "fullHeatingCommand"
            })?;
            Box::new(move |v| {
                let predicate = if cooling {
                    rules::g36::mzvav::fc13::predicate
                } else {
                    rules::g36::mzvav::fc07::predicate
                };
                predicate(
                    v.processed[supply]?,
                    v.current[setpoint]?,
                    v.current[command]?,
                    error,
                    threshold,
                )
            })
        }
        OutdoorWarm | OutdoorCold => {
            let outdoor = plan.index(OUTDOOR)?;
            let setpoint = plan.index(SUPPLY_SETPOINT)?;
            let eo = get("outdoorAirError")?;
            let rise = get("supplyFanTemperatureRise")?;
            let es = get("supplyAirError")?;
            Box::new(move |v| {
                let (o, sp) = (v.processed[outdoor]?, v.current[setpoint]?);
                Some(if matches!(kind, OutdoorWarm) {
                    rules::g36::mzvav::fc09::predicate(o, sp, eo, rise, es)
                } else {
                    rules::g36::mzvav::fc11::predicate(o, sp, eo, rise, es)
                })
            })
        }
        OutdoorPair => {
            let mixed = plan.index(MIXED)?;
            let outdoor = plan.index(OUTDOOR)?;
            let em = get("mixedAirError")?;
            let eo = get("outdoorAirError")?;
            Box::new(move |v| {
                rules::g36::mzvav::fc10::predicate(
                    v.processed[mixed]?,
                    v.processed[outdoor]?,
                    em,
                    eo,
                )
            })
        }
        CoolingCoilDrop | HeatingCoilRise => {
            let cooling = matches!(kind, CoolingCoilDrop);
            let entering = plan.index(if cooling {
                COOLING_ENTERING
            } else {
                HEATING_ENTERING
            })?;
            let leaving = plan.index(if cooling {
                COOLING_LEAVING
            } else {
                HEATING_LEAVING
            })?;
            let ei = get("enteringAirError")?;
            let el = get("leavingAirError")?;
            let fan = get("includedFanTemperatureRise")?;
            Box::new(move |v| {
                let predicate = if cooling {
                    rules::g36::mzvav::fc14::predicate
                } else {
                    rules::g36::mzvav::fc15::predicate
                };
                predicate(v.processed[entering]?, v.processed[leaving]?, ei, el, fan)
            })
        }
        OutdoorFraction => unreachable!("fraction kernel compiled above"),
    };
    Ok(NativeKernel::Temperature(predicate))
}
