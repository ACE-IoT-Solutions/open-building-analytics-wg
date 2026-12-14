//! Independent-window summary classification expressed entirely in standard blocks.
use crate::graph::Graph;
use cdl_model::Value;
fn integral(g: &mut Graph, signal: &str, interval: &str, commit: &str) -> String {
    let held = g.sample_bool(signal, commit);
    let run = g.and(&held, interval);
    let real = g.real(&run);
    let block = g.block(
        "Reals.IntegratorWithReset",
        &[("k", Value::Real(1.)), ("y_start", Value::Real(0.))],
    );
    let no = g.bc(false);
    let z = g.c(0.);
    g.wire(&real, &format!("{block}.u"));
    g.wire(&no, &format!("{block}.trigger"));
    g.wire(&z, &format!("{block}.y_reset_in"));
    format!("{block}.y")
}
#[allow(clippy::too_many_arguments)]
pub fn attach(
    g: &mut Graph,
    active: &str,
    unsupported: &str,
    proof: &str,
    valid: &str,
    confirmed: &str,
    interval: &str,
    commit: &str,
    rows: &str,
) {
    let active = integral(g, active, interval, commit);
    let excluded = integral(g, unsupported, interval, commit);
    let covered = integral(g, valid, interval, commit);
    let fault = integral(g, confirmed, interval, commit);
    let z = g.c(0.);
    let one = g.c(1.);
    let positive = g.gt(&active, &z);
    let denom = g.switch(&active, &positive, &one);
    let fraction = g.bin("Reals.Divide", &covered, &denom);
    let floor = g.parameter("coverageFloor");
    let low = g.lt(&fraction, &floor);
    let cov = g.gt(&covered, &z);
    let insufficient = g.all(&[positive.clone(), cov.clone(), low]);
    let fault = g.switch(&z, &insufficient, &fault);
    let off = g.not(proof);
    let off = g.and(&off, "valid_supply_fan_operating_status");
    let not_off = g.not(&off);
    let event = g.and(&not_off, commit);
    let latch = g.block("Logical.Latch", &[]);
    g.wire(&event, &format!("{latch}.u"));
    let no = g.bc(false);
    g.wire(&no, &format!("{latch}.clr"));
    let all_off = g.not(&format!("{latch}.y"));
    let unknown_proof = g.not("valid_supply_fan_operating_status");
    let unknown = integral(g, &unknown_proof, interval, commit);
    let unproven = g.gt(&unknown, &z);
    let proven = g.not(&unproven);
    let excluded = g.gt(&excluded, &z);
    let inapplicable = g.and(&excluded, &proven);
    let fault_pos = g.gt(&fault, &z);
    let pass = g.c(6.);
    let f = g.c(7.);
    let mut code = g.switch(&f, &fault_pos, &pass);
    let no_active = g.not(&positive);
    let unsupported_status = g.and(&no_active, &inapplicable);
    for (cond, n) in [
        (insufficient, 5.),
        (g.not(&cov), 4.),
        (no_active, 3.),
        (unsupported_status, 8.),
        (all_off, 2.),
        (g.not(rows), 1.),
    ] {
        let v = g.c(n);
        code = g.switch(&v, &cond, &code);
    }
    for (name, value) in [
        ("activeSeconds", active),
        ("coveredSeconds", covered),
        ("faultSeconds", fault),
        ("status_code", code),
    ] {
        g.output(name, &value, false);
    }
}
