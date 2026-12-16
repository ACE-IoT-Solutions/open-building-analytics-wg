//! Handwritten literal SZ predicates. Inputs are already qualified independent banks/current roles.
use super::arithmetic::{Cause, Number as N, Truth as T};
use std::collections::BTreeMap;
pub type Inputs = BTreeMap<String, N>;
fn get(inputs: &Inputs, key: &str) -> N {
    inputs
        .get(key)
        .copied()
        .unwrap_or(N::Unknown(Cause::Missing))
}
fn gt(a: N, b: N) -> T {
    a.compare(b, |a, b| a > b)
}
fn ge(a: N, b: N) -> T {
    a.compare(b, |a, b| a >= b)
}
fn lt(a: N, b: N) -> T {
    a.compare(b, |a, b| a < b)
}
fn le(a: N, b: N) -> T {
    a.compare(b, |a, b| a <= b)
}
fn rss(a: N, b: N) -> N {
    a.mul(a).add(b.mul(b)).sqrt()
}
pub fn evaluate(condition: u8, inputs: &Inputs) -> T {
    let v = |k| get(inputs, k);
    match condition {
        2 => lt(
            v("Mmean").add(v("eM")),
            v("Rmean").sub(v("eR")).min(v("Omean").sub(v("eO"))),
        ),
        3 => gt(
            v("Mmean").sub(v("eM")),
            v("Rmean").add(v("eR")).max(v("Omean").add(v("eO"))),
        ),
        4 => gt(v("transitions"), v("maxTransitions")),
        5 => le(
            v("Smean").add(v("eS")),
            v("Mmean").sub(v("eM")).add(v("fanRise")),
        ),
        6 => ge(v("Rmean").sub(v("Omean")).abs(), v("minimumSeparationK")).assess_when(|| {
            gt(
                v("Rmean").sub(v("Mmean")).abs(),
                v("Omean").sub(v("Mmean")).abs(),
            )
            .or(gt(
                v("selectedOutdoorFraction")
                    .sub(v("minimumOutdoorFraction"))
                    .abs(),
                v("flowErrorPercentagePoints"),
            ))
        }),
        7 => lt(v("Smean"), v("SP").sub(v("eS"))).and(ge(v("H"), N::Known(99.))),
        8 => gt(
            v("Smean").sub(v("fanRise")).sub(v("Mmean")).abs(),
            rss(v("eS"), v("eM")),
        ),
        9 => gt(
            v("Omean").sub(v("eO")),
            v("SP").sub(v("fanRise")).add(v("eS")),
        ),
        10 => gt(v("Mmean").sub(v("Omean")).abs(), rss(v("eM"), v("eO"))),
        11 => lt(
            v("Omean").add(v("eO")),
            v("SP").sub(v("fanRise")).sub(v("eS")),
        ),
        12 => ge(
            v("Smean").sub(v("eS")).sub(v("fanRise")),
            v("Mmean").add(v("eM")),
        ),
        13 => gt(v("Smean"), v("CSP").add(v("eS"))).and(ge(v("C"), N::Known(99.))),
        14 => ge(
            v("CEmean").sub(v("CLmean")),
            rss(v("eCE"), v("eCL")).sub(v("includedFanRise")),
        ),
        15 => ge(
            v("HLmean").sub(v("HEmean")),
            rss(v("eHE"), v("eHL")).add(v("includedFanRise")),
        ),
        _ => T::Unknown(Cause::Structural),
    }
}
pub fn linear_total(speed: N, design_flow: N, max_speed: N) -> N {
    speed.mul(design_flow).div(max_speed)
}
pub fn thermal_fraction(mixed: N, ret: N, outdoor: N) -> N {
    N::Known(100.).mul(mixed.sub(ret).div(outdoor.sub(ret)))
}
pub fn flow_fraction(flow: N, total: N) -> N {
    match total {
        N::Known(value) if value <= 0. => N::Unknown(Cause::Ineligible),
        _ => N::Known(100.).mul(flow.div(total)),
    }
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn fan_flow_is_linear_and_thermal_order_is_literal() {
        assert_eq!(
            linear_total(N::Known(25.), N::Known(8.), N::Known(100.)),
            N::Known(2.)
        );
        assert_eq!(
            thermal_fraction(N::Known(15.), N::Known(20.), N::Known(0.)),
            N::Known(25.)
        );
    }
    #[test]
    fn full_command_starts_at_99() {
        let input = Inputs::from([
            ("Smean".into(), N::Known(10.)),
            ("SP".into(), N::Known(20.)),
            ("eS".into(), N::Known(1.)),
            ("H".into(), N::Known(99.)),
        ]);
        assert_eq!(evaluate(7, &input), T::Known(true));
    }
}
