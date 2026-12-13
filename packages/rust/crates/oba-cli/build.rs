use std::{env, process::Command};
fn main() {
    let rustc = env::var("RUSTC").unwrap_or_else(|_| "rustc".into());
    let version = Command::new(rustc)
        .arg("--version")
        .output()
        .expect("rustc version");
    println!(
        "cargo:rustc-env=OBA_RUST_VERSION={}",
        String::from_utf8(version.stdout).unwrap().trim()
    );
}
