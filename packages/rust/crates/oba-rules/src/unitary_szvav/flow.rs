//! Original outdoor-fraction assembly, moved without scientific changes.
use super::{
    admission::Request,
    arithmetic::{Cause, Number as N},
    fold::number,
    predicate::{self, Inputs},
    schema,
};
pub(super) fn apply(r: &Request, row: usize, inputs: &mut Inputs) {
    let b = r.binding();
    let value = |role| number(r.role_number(role, row));
    let total = if b["totalFlow"]["source"] == "measured" {
        value("total")
    } else {
        let speed = value("speed");
        let max = b["totalFlow"]["MaxCoolSpeed"]
            .get("constant")
            .map(|v| number(schema::number(v)))
            .unwrap_or_else(|| value("maxSpeed"));
        let speed = domain(speed, |v| (0. ..=100.).contains(&v));
        let max = domain(max, |v| v > 0. && v <= 100.);
        predicate::linear_total(
            speed,
            number(schema::number(
                &b["totalFlow"]["designCoolingFlow"]["constant"],
            )),
            max,
        )
    };
    let minimum = domain(value("minimumDemand"), |v| v >= 0.);
    inputs.insert(
        "minimumOutdoorFraction".into(),
        predicate::flow_fraction(minimum, total),
    );
    let selected = if b["method"] == "thermalRatio" {
        predicate::thermal_fraction(value("M"), value("R"), value("O"))
    } else {
        predicate::flow_fraction(domain(value("outdoorFlow"), |v| v >= 0.), total)
    };
    inputs.insert("selectedOutdoorFraction".into(), selected);
}
fn domain(value: N, predicate: impl FnOnce(f64) -> bool) -> N {
    match value {
        N::Known(v) if !predicate(v) => N::Unknown(Cause::Ineligible),
        other => other,
    }
}
