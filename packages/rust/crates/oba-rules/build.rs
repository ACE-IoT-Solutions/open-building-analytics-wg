use std::{env, fs, path::PathBuf};
fn main() {
    let root = PathBuf::from(env::var("CARGO_MANIFEST_DIR").unwrap()).join("../../../..");
    let paths = [
        "g36.mzvav/fc01",
        "g36.mzvav/fc02",
        "g36.mzvav/fc03",
        "g36.mzvav/fc04",
        "g36.mzvav/fc05",
        "g36.mzvav/fc06",
        "g36.mzvav/fc07",
        "g36.mzvav/fc08",
        "g36.mzvav/fc09",
        "g36.mzvav/fc10",
        "g36.mzvav/fc11",
        "g36.mzvav/fc12",
        "g36.mzvav/fc13",
        "g36.mzvav/fc14",
        "g36.mzvav/fc15",
        "oba/sensor-flatline",
    ];
    let cards: Vec<serde_json::Value> = paths
        .iter()
        .map(|p| {
            let path = root.join("rules").join(p).join("card.yaml");
            println!("cargo:rerun-if-changed={}", path.display());
            serde_json::from_str(&fs::read_to_string(path).unwrap())
                .expect("slice cards use JSON-compatible YAML")
        })
        .collect();
    fs::write(
        PathBuf::from(env::var("OUT_DIR").unwrap()).join("cards.json"),
        serde_json::to_string(&cards).unwrap(),
    )
    .unwrap();
}
