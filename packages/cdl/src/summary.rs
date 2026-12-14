use crate::graph::Graph;
use cdl_model::Value;
use serde_json::Value as Json;
fn integral(g: &mut Graph, flag: &str, eligible: &str, commit: &str) -> String {
    let held = g.sample_bool(flag, commit);
    let running = g.and(&held, eligible);
    let real = g.real(&running);
    let block = g.block(
        "Reals.IntegratorWithReset",
        &[("k", Value::Real(1.)), ("y_start", Value::Real(0.))],
    );
    let no = g.bc(false);
    let zero = g.c(0.);
    g.wire(&real, &format!("{block}.u"));
    g.wire(&no, &format!("{block}.trigger"));
    g.wire(&zero, &format!("{block}.y_reset_in"));
    format!("{block}.y")
}
pub struct Signals<'a> {
    pub proof: &'a str,
    pub valid: &'a str,
    pub confirmed: &'a str,
    pub eligible: &'a str,
    pub commit: &'a str,
    pub rows: &'a str,
}
pub fn attach(g: &mut Graph, signals: Signals<'_>, _p: &Json) {
    let Signals {
        proof,
        valid,
        confirmed,
        eligible,
        commit,
        rows,
    } = signals;
    let active = integral(g, proof, eligible, commit);
    let covered = integral(g, valid, eligible, commit);
    let fault = integral(g, confirmed, eligible, commit);
    let zero = g.c(0.);
    let one = g.c(1.);
    let positive = g.gt(&active, &zero);
    let denominator = g.switch(&active, &positive, &one);
    let fraction = g.bin("Reals.Divide", &covered, &denominator);
    let floor = g.parameter("coverageFloor");
    let low = g.lt(&fraction, &floor);
    let cov_positive = g.gt(&covered, &zero);
    let insufficient = g.all(&[positive.clone(), cov_positive.clone(), low]);
    let fault = g.switch(&zero, &insufficient, &fault);
    let known_off = g.not(proof);
    let known_off = g.and(&known_off, "valid_supply_fan_operating_status");
    let not_off = g.not(&known_off);
    let event = g.and(&not_off, commit);
    let latch = g.block("Logical.Latch", &[]);
    g.wire(&event, &format!("{latch}.u"));
    let no = g.bc(false);
    g.wire(&no, &format!("{latch}.clr"));
    let all_off = g.not(&format!("{latch}.y"));
    let fault_positive = g.gt(&fault, &zero);
    let pass = g.c(6.);
    let fault_code = g.c(7.);
    let mut code = g.switch(&fault_code, &fault_positive, &pass);
    for (condition, value) in [
        (insufficient, 5.),
        (g.not(&cov_positive), 4.),
        (g.not(&positive), 3.),
        (all_off, 2.),
        (g.not(rows), 1.),
    ] {
        let value = g.c(value);
        code = g.switch(&value, &condition, &code);
    }
    g.output("activeSeconds", &active, false);
    g.output("coveredSeconds", &covered, false);
    g.output("faultSeconds", &fault, false);
    g.output("status_code", &code, false);
}
