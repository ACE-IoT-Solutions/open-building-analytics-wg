//! Private binary64 reduction substrate, handwritten from the independently pinned
//! NumPy/pandas algorithms. No fast-math, input cache, or source-engine calls.

/// The inner NumPy pairwise helper; caller still applies the reduction identity.
fn pairwise(values: &[f64]) -> f64 {
    match values.len() {
        0..=7 => values.iter().fold(-0.0, |sum, value| sum + value),
        8..=128 => {
            let mut lanes = [0.0; 8];
            lanes.copy_from_slice(&values[..8]);
            let stop = values.len() - values.len() % 8;
            for block in values[8..stop].chunks_exact(8) {
                for lane in 0..8 {
                    lanes[lane] += block[lane];
                }
            }
            let left = (lanes[0] + lanes[1]) + (lanes[2] + lanes[3]);
            let right = (lanes[4] + lanes[5]) + (lanes[6] + lanes[7]);
            values[stop..]
                .iter()
                .fold(left + right, |sum, value| sum + value)
        }
        _ => {
            let half = values.len() / 2;
            let split = half - half % 8;
            pairwise(&values[..split]) + pairwise(&values[split..])
        }
    }
}

/// Source whole reduction adds its positive-zero identity, even for [-0].
pub(crate) fn sum(values: &[f64]) -> f64 {
    0.0 + pairwise(values)
}

/// pandas skip-NA reduction replaces missing entries before the NumPy reduction.
pub(crate) fn nan_sum(values: &[f64]) -> f64 {
    let finite_or_zero: Vec<f64> = values
        .iter()
        .map(|value| if value.is_nan() { 0.0 } else { *value })
        .collect();
    sum(&finite_or_zero)
}

#[derive(Default)]
pub(crate) struct Compensated {
    total: f64,
    compensation: f64,
}

impl Compensated {
    /// Exact operation order of pandas' group_cumsum floating branch.
    pub(crate) fn add(&mut self, value: f64) -> f64 {
        let corrected = value - self.compensation;
        let next = self.total + corrected;
        self.compensation = (next - self.total) - corrected;
        self.total = next;
        next
    }
}
