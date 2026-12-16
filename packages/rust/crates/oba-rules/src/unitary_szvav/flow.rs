//! Original outdoor-fraction assembly, moved without scientific changes.
use super::{
    admission::Request,
    arithmetic::{Cause, Number as N},
    columns::Handle,
    fold::number,
    predicate::{self, Inputs},
    schema,
};
pub(super) struct Bindings {
    total: Handle,
    speed: Handle,
    max_speed: Handle,
    minimum: Handle,
    outdoor: Handle,
    mixed: Handle,
    return_air: Handle,
    outside: Handle,
}
impl Bindings {
    pub(super) fn new(r: &Request) -> Self {
        Self {
            total: r.role_handle("total"),
            speed: r.role_handle("speed"),
            max_speed: r.role_handle("maxSpeed"),
            minimum: r.role_handle("minimumDemand"),
            outdoor: r.role_handle("outdoorFlow"),
            mixed: r.role_handle("M"),
            return_air: r.role_handle("R"),
            outside: r.role_handle("O"),
        }
    }
}
pub(super) fn apply(r: &Request, bindings: &Bindings, row: usize, inputs: &mut Inputs) {
    let b = r.binding();
    let value = |handle| number(r.number_at(handle, row));
    let total = if b["totalFlow"]["source"] == "measured" {
        value(bindings.total)
    } else {
        let speed = value(bindings.speed);
        let max = b["totalFlow"]["MaxCoolSpeed"]
            .get("constant")
            .map(|v| number(schema::number(v)))
            .unwrap_or_else(|| value(bindings.max_speed));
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
    let minimum = domain(value(bindings.minimum), |v| v >= 0.);
    inputs.insert(
        "minimumOutdoorFraction".into(),
        predicate::flow_fraction(minimum, total),
    );
    let selected = if b["method"] == "thermalRatio" {
        predicate::thermal_fraction(
            value(bindings.mixed),
            value(bindings.return_air),
            value(bindings.outside),
        )
    } else {
        predicate::flow_fraction(domain(value(bindings.outdoor), |v| v >= 0.), total)
    };
    inputs.insert("selectedOutdoorFraction".into(), selected);
}
fn domain(value: N, predicate: impl FnOnce(f64) -> bool) -> N {
    match value {
        N::Known(v) if !predicate(v) => N::Unknown(Cause::Ineligible),
        other => other,
    }
}
