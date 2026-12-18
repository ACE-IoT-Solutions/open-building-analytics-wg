//! PRIVATE numeric source Stull/Magnus primitives, not a public unit adapter.
//! Source internal DEG_C/%RH. Explicit SI conversion/provenance belongs at facade.

pub(crate) fn dewpoint(dry: Option<f64>, humidity: Option<f64>) -> Option<f64> {
    let (temperature, rh) = dry.zip(humidity)?;
    let rh = rh.clamp(0.1, 100.0);
    let gamma = (rh / 100.0).ln() + (17.625 * temperature) / (243.04 + temperature);
    Some((243.04 * gamma) / (17.625 - gamma))
}

pub(crate) fn wetbulb(dry: Option<f64>, humidity: Option<f64>) -> Option<f64> {
    let (temperature, rh) = dry.zip(humidity)?;
    let rh = rh.clamp(5.0, 99.0);
    Some(
        temperature * (0.151977 * (rh + 8.313659).sqrt()).atan() + (temperature + rh).atan()
            - (rh - 1.676331).atan()
            + 0.00391838 * rh.powf(1.5) * (0.023101 * rh).atan()
            - 4.686035,
    )
}
