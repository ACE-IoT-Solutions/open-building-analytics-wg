//! Typed-array browser bindings for native educational rule kernels.
#![deny(missing_docs)]
#![forbid(unsafe_code)]
mod aircx;
mod apar;
mod economizer;
pub use aircx::{preflight_aircx, preflight_aircx_configuration, run_aircx};
