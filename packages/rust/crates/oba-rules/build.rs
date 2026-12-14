use std::{env, fs, path::PathBuf};
fn main() {
    let root = PathBuf::from(env::var("CARGO_MANIFEST_DIR").unwrap()).join("../../../..");
    let rules = root.join("rules");
    println!("cargo:rerun-if-changed={}", rules.display());
    let mut paths = Vec::new();
    for family in fs::read_dir(&rules).expect("rule families") {
        let family = family.expect("family entry").path();
        if !family.is_dir() {
            continue;
        }
        for local in fs::read_dir(family).expect("family cards") {
            let path = local.expect("card entry").path().join("card.yaml");
            if path.is_file() {
                paths.push(path);
            }
        }
    }
    paths.sort();
    let mut cards: Vec<serde_json::Value> = paths
        .iter()
        .map(|path| {
            println!("cargo:rerun-if-changed={}", path.display());
            serde_json::from_str(&fs::read_to_string(path).unwrap())
                .expect("cards use JSON-compatible YAML")
        })
        .collect();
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
