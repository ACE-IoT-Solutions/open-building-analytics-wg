//! Unregistered educational reference screening candidate, not commissioned controls.
pub(super) mod boundary;
mod clock;
#[cfg(test)]
pub(super) mod controls;
mod daily;
pub(super) mod engine;
mod evidence;
mod leaves;
mod numeric;
mod output;
mod sensor;
mod shape;
#[cfg(test)]
use serde_json::{json, Value};
pub(crate) type Failure = (&'static str, String);
pub(crate) type Result<T> = std::result::Result<T, Failure>;
#[cfg(test)]
pub fn evaluate_condition(
    id: &str,
    frame: &Value,
    binding: &Value,
    parameters: Option<&Value>,
) -> Value {
    match boundary::admit(id, frame, binding, parameters) {
        Ok(run) => engine::evaluate(run),
        Err((code, path)) => json!({"error":{"code":code,"path":path}}),
    }
}

#[cfg(test)]
mod peer_controls;
