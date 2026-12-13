//! Public-addendum interpretation; full Guideline36-2024 review remains open.
/// Low averaged duct pressure while fan command is near full load.
pub fn predicate(
    pressure: f64,
    setpoint: f64,
    speed: f64,
    pressure_error: f64,
    full_load: f64,
    speed_error: f64,
) -> bool {
    pressure < setpoint - pressure_error && speed >= full_load - speed_error
}
