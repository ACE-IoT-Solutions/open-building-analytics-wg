//! Handwritten current-value source predicates; no SQL or expression-tree evaluator.
use super::{
    error::{Error, Result},
    input::Row,
    literals,
    parameters::{fan_threshold, Parameters},
};
pub(crate) const C: &str = "cooling_valve_position_command";
pub(crate) const H: &str = "heating_valve_position_command";
pub(crate) const D: &str = "outdoor_air_intake_damper_position_command";
const P: &str = "discharge_air_static_pressure";
const PS: &str = "discharge_air_static_pressure_setpoint";
const V: &str = "supply_fan_speed_command";
const M: &str = "mixed_air_temperature";
const R: &str = "return_air_temperature";
const O: &str = "outdoor_air_intake_temperature";
const S: &str = "discharge_air_temperature";
const SP: &str = "discharge_air_temperature_setpoint";
fn finite(value: f64) -> Result<f64> {
    if value.is_finite() {
        Ok(value)
    } else {
        Err(Error::new(
            "float_overflow",
            "Source float8 arithmetic overflow",
        ))
    }
}
fn add(a: f64, b: f64) -> Result<f64> {
    finite(a + b)
}
fn sub(a: f64, b: f64) -> Result<f64> {
    finite(a - b)
}
fn mul(a: f64, b: f64) -> Result<f64> {
    let v = finite(a * b)?;
    if v == 0.0 && a != 0.0 && b != 0.0 {
        Err(Error::new("float_underflow", "Source product underflow"))
    } else {
        Ok(v)
    }
}
fn div(a: f64, b: f64) -> Result<f64> {
    if b == 0.0 {
        return Err(Error::new(
            "division_by_zero",
            "Source float8 division by zero",
        ));
    }
    let v = finite(a / b)?;
    if v == 0.0 && a != 0.0 {
        Err(Error::new("float_underflow", "Source quotient underflow"))
    } else {
        Ok(v)
    }
}
fn present<const N: usize>(row: &Row, names: [&str; N]) -> Option<[f64; N]> {
    let mut result = [0.0; N];
    for (i, key) in names.iter().enumerate() {
        result[i] = row.get(*key).copied().flatten()?;
    }
    Some(result)
}
pub(crate) fn coalesce(row: &Row, key: &str) -> f64 {
    row.source_coalesce(key)
}
fn economical(row: &Row, p: &Parameters) -> bool {
    coalesce(row, D) > p.get("econ_min_pos") && coalesce(row, C) < p.get("clg_inactive_max")
}
fn full_cooling(row: &Row, p: &Parameters) -> bool {
    coalesce(row, C) > p.get("clg_on_min") && coalesce(row, D) > p.get("econ_full_open")
}
fn outer(row: &Row, p: &Parameters) -> bool {
    coalesce(row, D) <= p.get("econ_min_pos") || coalesce(row, D) > p.get("econ_full_open")
}
pub(crate) fn evaluate(id: &str, row: &Row, p: &Parameters) -> Result<bool> {
    let w = |key| p.get(key);
    match id {
        "FC1" => {
            let Some([pressure, target, speed]) = present(row, [P, PS, V]) else {
                return Ok(false);
            };
            Ok(pressure < sub(target, w("eps_dsp"))? && speed >= fan_threshold(p)?)
        }
        "FC2" => {
            let Some([mixed, returned, outdoor]) = present(row, [M, R, O]) else {
                return Ok(false);
            };
            Ok(add(mixed, w("eps_mat"))?
                < sub(returned, w("eps_rat"))?.min(sub(outdoor, w("eps_oat"))?))
        }
        "FC3" => {
            let Some([mixed, returned, outdoor]) = present(row, [M, R, O]) else {
                return Ok(false);
            };
            Ok(sub(mixed, w("eps_mat"))?
                > add(returned, w("eps_rat"))?.max(add(outdoor, w("eps_oat"))?))
        }
        "FC5" => {
            let Some([supply, mixed, heating]) = present(row, [S, M, H]) else {
                return Ok(false);
            };
            Ok(heating > w("htg_on_min")
                && add(supply, w("eps_sat"))?
                    <= add(sub(mixed, w("eps_mat"))?, w("delta_supply_fan"))?)
        }
        "FC6" => {
            let Some([mixed, returned, outdoor, _command, total]) = present(
                row,
                [
                    M,
                    R,
                    O,
                    "supply_fan_command",
                    "terminal_unit_discharge_air_total_volume_flow_rate",
                ],
            ) else {
                return Ok(false);
            };
            if total <= 0.0 || sub(returned, outdoor)?.abs() < w("oat_rat_delta_min") {
                return Ok(false);
            }
            let numerator = sub(mixed, returned)?;
            let denominator = sub(outdoor, returned)?;
            let target = div(w("min_flow_design"), total)?;
            if denominator == 0.0 {
                return Ok(false);
            }
            Ok(mul(sub(div(numerator, denominator)?, target)?.abs(), 100.0)? > w("eps_airflow"))
        }
        "FC7" => {
            let Some([supply, target]) = present(row, [S, SP]) else {
                return Ok(false);
            };
            Ok(supply < sub(target, w("eps_sat"))? && coalesce(row, H) >= w("htg_full_min"))
        }
        "FC8" => {
            let Some([supply, mixed]) = present(row, [S, M]) else {
                return Ok(false);
            };
            if !economical(row, p) {
                return Ok(false);
            }
            Ok(sub(sub(supply, w("delta_supply_fan"))?, mixed)?.abs()
                > literals::rss(w("eps_sat"), w("eps_mat"), None)?)
        }
        "FC9" => {
            let Some([outdoor, target]) = present(row, [O, SP]) else {
                return Ok(false);
            };
            if !economical(row, p) {
                return Ok(false);
            }
            Ok(sub(outdoor, w("eps_oat"))?
                > add(sub(target, w("delta_supply_fan"))?, w("eps_sat"))?)
        }
        "FC10" => {
            let Some([mixed, outdoor]) = present(row, [M, O]) else {
                return Ok(false);
            };
            if !full_cooling(row, p) {
                return Ok(false);
            }
            Ok(sub(mixed, outdoor)?.abs() > literals::rss(w("eps_mat"), w("eps_oat"), None)?)
        }
        "FC11" => {
            let Some([outdoor, target]) = present(row, [O, SP]) else {
                return Ok(false);
            };
            if !full_cooling(row, p) {
                return Ok(false);
            }
            Ok(add(outdoor, w("eps_oat"))?
                < sub(sub(target, w("delta_supply_fan"))?, w("eps_sat"))?)
        }
        "FC12" => {
            let Some([supply, mixed]) = present(row, [S, M]) else {
                return Ok(false);
            };
            Ok(coalesce(row, C) > w("clg_on_min")
                && sub(sub(supply, w("eps_sat"))?, w("delta_supply_fan"))?
                    > add(mixed, w("eps_mat"))?
                && outer(row, p))
        }
        "FC13-SAT-HIGH" => {
            let Some([supply, target]) = present(row, [S, SP]) else {
                return Ok(false);
            };
            Ok(coalesce(row, C) >= w("clg_full_min")
                && supply > add(target, w("eps_sat"))?
                && outer(row, p))
        }
        "FC14" => {
            let Some([entering, leaving]) = present(
                row,
                [
                    "cooling_coil_inlet_air_temperature",
                    "cooling_coil_outlet_air_temperature",
                ],
            ) else {
                return Ok(false);
            };
            if !(coalesce(row, C) < w("clg_inactive_max")
                && (coalesce(row, D) > w("econ_min_pos") || coalesce(row, H) > w("htg_on_min")))
            {
                return Ok(false);
            }
            Ok(sub(entering, leaving)?
                >= literals::rss(w("eps_ccet"), w("eps_cclt"), Some(w("delta_supply_fan")))?)
        }
        "FC15" => {
            let Some([entering, leaving, heating]) = present(
                row,
                [
                    "heating_coil_inlet_air_temperature",
                    "heating_coil_outlet_air_temperature",
                    H,
                ],
            ) else {
                return Ok(false);
            };
            if heating > w("htg_on_min") {
                return Ok(false);
            }
            let damper = coalesce(row, D);
            let cooling = coalesce(row, C);
            let region = damper > w("econ_min_pos") && cooling < w("clg_inactive_max")
                || cooling > w("clg_on_min") && damper <= w("econ_min_pos")
                || cooling > w("clg_on_min") && damper > w("econ_full_open");
            Ok(region
                && sub(leaving, entering)?
                    >= literals::rss(w("eps_hcet"), w("eps_hclt"), Some(w("delta_supply_fan")))?)
        }
        _ => Err(Error::new(
            "unsupported_profile",
            "Source predicate unavailable",
        )),
    }
}
