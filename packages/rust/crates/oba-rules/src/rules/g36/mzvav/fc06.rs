//! Thermal outdoor-air fraction with separate input eligibility; no station fallback.
use crate::stages::{Kernel, Operands, Plan};

const NAMES: &[&str] = &[
    "temperatureSeparation",
    "estimatedOutdoorAirFraction",
    "minimumOutdoorAirFraction",
    "inputEligibility",
];
/// Compiled operand indices and fixed row-local diagnostics for the handwritten FC06 kernel.
pub struct ThermalFraction {
    mixed: usize,
    returned: usize,
    outdoor: usize,
    minimum: usize,
    total: usize,
    separation: f64,
    allowance: f64,
    diagnostics: [Option<f64>; 4],
}
fn finite(value: f64) -> Option<f64> {
    value.is_finite().then_some(value)
}
impl ThermalFraction {
    /// Bind each role once; no per-observation names, maps or diagnostic containers are built.
    pub fn new(plan: &Plan, separation: f64, allowance: f64) -> Result<Self, String> {
        Ok(Self {
            mixed: plan.index("mixed_air_temperature")?,
            returned: plan.index("return_air_temperature")?,
            outdoor: plan.index("outdoor_air_temperature_reference")?,
            minimum: plan.index("active_minimum_outdoor_air_volume_flow_rate_setpoint")?,
            total: plan.index("air_handling_unit_total_air_volume_flow_rate")?,
            separation,
            allowance,
            diagnostics: [None; 4],
        })
    }
}
impl Kernel for ThermalFraction {
    fn diagnostic_names(&self) -> &'static [&'static str] {
        NAMES
    }
    fn clear_diagnostics(&mut self) {
        self.diagnostics = [None; 4];
    }
    fn diagnostic_value(&self, index: usize) -> Option<f64> {
        self.diagnostics.get(index).copied().flatten()
    }
    fn evaluate(&mut self, values: &Operands<'_>) -> Option<bool> {
        let mixed = values.current[self.mixed]?;
        let returned = values.current[self.returned]?;
        let outdoor = values.current[self.outdoor]?;
        let minimum = values.current[self.minimum]?;
        let total = values.current[self.total]?;
        let separation =
            finite((values.processed[self.returned]? - values.processed[self.outdoor]?).abs());
        let denominator = finite(outdoor - returned);
        let actual = denominator
            .filter(|d| *d != 0.)
            .and_then(|d| finite(mixed - returned).and_then(|n| finite(100. * (n / d))));
        let target = if total > 0. && minimum >= 0. {
            finite(100. * (minimum / total))
        } else {
            None
        };
        self.diagnostics[..3].copy_from_slice(&[separation, actual, target]);
        if total <= 0.
            || minimum < 0.
            || returned == outdoor
            || separation.is_some_and(|s| s < self.separation)
        {
            self.diagnostics[3] = Some(0.);
            return None;
        }
        // Unrepresentable finite-input arithmetic is unavailable evidence, never an infinity fault.
        separation?;
        self.diagnostics[3] = Some(1.);
        let mismatch = finite((actual? - target?).abs())?;
        Some(mismatch > self.allowance)
    }
}
