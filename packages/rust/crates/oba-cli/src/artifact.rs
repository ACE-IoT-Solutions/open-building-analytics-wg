//! Optional external fixture custody; native catalog and kernels remain compiled in.
use std::path::PathBuf;
pub fn fixture_root(selected: Option<String>) -> PathBuf {
    selected
        .map(PathBuf::from)
        .unwrap_or_else(|| PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../../.."))
}
