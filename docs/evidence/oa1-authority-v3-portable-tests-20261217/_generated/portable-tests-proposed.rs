//! All scientific expected fields are frozen hand/source assets, never candidate output.
use super::*;
use std::{fs, path::PathBuf};
fn repo() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("_generated/test-fixtures")
}
fn draft() -> PathBuf {
    repo().join("docs/evidence/oa1-canonical-contract-draft-20261216")
}
fn read(path: impl AsRef<std::path::Path>) -> Value {
    serde_json::from_slice(&fs::read(path).unwrap()).unwrap()
}
fn admission() -> Admission<'static> {
    Admission {
        profile: PROFILE,
        rule: RULE,
        enabled: true,
    }
}
fn healthy() -> Value {
    read(draft().join("_generated/initial-seven/healthy/request.json"))
}
fn evaluate(request: &Value) -> Result<Output> {
    run(
        RULE,
        &serde_json::to_vec(request).unwrap(),
        Some(&admission()),
    )
}
fn keep(id: &str, value: &std::result::Result<Output, Error>) {
    if let Ok(directory) = std::env::var("OBA_OA1_RUST_PROOF") {
        let path = PathBuf::from(directory).join(format!("{id}.json"));
        fs::create_dir_all(path.parent().unwrap()).unwrap();
        let body = match value {
            Ok(output) => output.envelope.clone(),
            Err(error) => {
                serde_json::json!({"code":error.code,"path":error.path,"message":error.message,"sqlstate":error.sqlstate})
            }
        };
        fs::write(path, serde_json::to_vec_pretty(&body).unwrap()).unwrap();
    }
}

mod fixtures;
mod guards;
