//! FC13: current own-AHU cooling command with independently averaged SAT.
/// Invalid percent commands are unknown evidence; no feedback or fractional fallback.
pub fn predicate(supply: f64, setpoint: f64, command: f64, error: f64, full: f64) -> Option<bool> {
    if !(0.0..=100.0).contains(&command) {
        return None;
    }
    Some(supply > setpoint + error && command >= full)
}
