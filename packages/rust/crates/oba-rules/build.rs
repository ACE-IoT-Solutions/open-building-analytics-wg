//! Build from the crate-local, hash-pinned metadata bundle; no checkout reads.
use sha2::{Digest, Sha256};
use std::{
    env, fs,
    path::{Component, Path, PathBuf},
};

fn main() {
    let root = PathBuf::from(env::var("CARGO_MANIFEST_DIR").unwrap());
    let manifest = root.join("bundle/manifest.json");
    println!("cargo:rerun-if-changed={}", manifest.display());
    let inventory: serde_json::Value =
        serde_json::from_slice(&fs::read(manifest).unwrap()).unwrap();
    assert_eq!(
        inventory["formatVersion"], 1,
        "unsupported metadata inventory"
    );
    let mut cards = Vec::new();
    let mut paths = std::collections::BTreeSet::new();
    for item in inventory["files"].as_array().expect("bundle files") {
        let relative = item["path"].as_str().expect("bundle path");
        assert!(
            relative.starts_with("bundle/")
                && Path::new(relative)
                    .components()
                    .all(|part| matches!(part, Component::Normal(_))),
            "unsafe bundle path"
        );
        assert!(paths.insert(relative), "duplicate bundle path");
        let path = root.join(relative);
        println!("cargo:rerun-if-changed={}", path.display());
        let bytes = fs::read(path).expect("bundled metadata file");
        assert_eq!(
            format!("{:x}", Sha256::digest(&bytes)),
            item["sha256"].as_str().unwrap(),
            "bundled metadata checksum mismatch: {relative}"
        );
        if relative.ends_with("/card.yaml") {
            cards.push(
                serde_json::from_slice::<serde_json::Value>(&bytes)
                    .expect("cards use JSON-compatible YAML"),
            );
        }
    }
    assert!(!cards.is_empty(), "empty bundled catalog");
    cards.sort_by_key(|card| card["id"].as_str().expect("card id").to_owned());
    for pair in cards.windows(2) {
        assert_ne!(pair[0]["id"], pair[1]["id"], "duplicate card id");
    }
    fs::write(
        PathBuf::from(env::var("OUT_DIR").unwrap()).join("cards.json"),
        serde_json::to_string(&cards).unwrap(),
    )
    .unwrap();
}
