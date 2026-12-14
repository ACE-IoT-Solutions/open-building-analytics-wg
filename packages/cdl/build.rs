fn main() {
    let compiler = std::env::var("RUSTC").unwrap_or_else(|_| "rustc".into());
    let output = std::process::Command::new(compiler)
        .arg("--version")
        .output()
        .expect("rustc version");
    let version = String::from_utf8(output.stdout).expect("UTF-8 rustc version");
    println!("cargo:rustc-env=OBA_CDL_RUSTC_VERSION={}", version.trim());
}
