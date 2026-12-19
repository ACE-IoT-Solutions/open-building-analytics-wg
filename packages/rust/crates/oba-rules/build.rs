//! Build from the crate-local, hash-pinned metadata bundle; no checkout reads.
use sha2::{Digest, Sha256};
use std::{
    env, fs,
    path::{Component, Path, PathBuf},
};

fn main() {
    let root = PathBuf::from(env::var("CARGO_MANIFEST_DIR").unwrap());
    // Native source snapshots are part of the crate source, not caller-controlled admission.
    let oa_source = root.join("src/minimum_oa/source/_generated");
    let contract_bytes = fs::read(oa_source.join("contract.json")).unwrap();
    assert_eq!(
        format!("{:x}", Sha256::digest(&contract_bytes)),
        "51e1f8acd143cd7ab28ca70c1865225ce89be05a57493dbc15328691077a752e",
        "OA native contract snapshot drift"
    );
    let contract: serde_json::Value = serde_json::from_slice(&contract_bytes).unwrap();
    let historical: std::collections::BTreeSet<&str> = contract["historicalAuthoringRefs"]
        .as_array()
        .expect("exact historical OA refs")
        .iter()
        .chain(contract["historicalTestRefs"].as_array().unwrap().iter())
        .map(|item| item["path"].as_str().unwrap())
        .collect();
    verify_source_tooling(&root, &contract);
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
    let mut cw_primary_cards = std::collections::BTreeMap::new();
    let mut cw_primary_manifest = None;
    let mut oa_files = std::collections::BTreeMap::new();
    let (mut oa_card, mut oa_registry) = (None, None);
    let (mut chw_card, mut chw_manifest) = (None, None);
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
        let source = item["source"].as_str().expect("bundle source");
        if historical.contains(source) {
            let mut target = root.clone();
            for part in Path::new(relative).components() {
                target.push(part.as_os_str());
                assert!(
                    !target.is_symlink(),
                    "historical OA witness alias: {relative}"
                );
            }
        }
        let bytes = fs::read(path).expect("bundled metadata file");
        assert_eq!(
            format!("{:x}", Sha256::digest(&bytes)),
            item["sha256"].as_str().unwrap(),
            "bundled metadata checksum mismatch: {relative}"
        );
        assert_eq!(
            relative,
            format!("bundle/{source}"),
            "bundle source/path mismatch"
        );
        oa_files.insert(
            source.to_owned(),
            item["sha256"].as_str().unwrap().to_owned(),
        );
        if [
            "rules/openfdd/cw-apr-1/card.yaml",
            "rules/openfdd/cw-fan-1/card.yaml",
            "rules/openfdd/cw-opt-1/card.yaml",
        ]
        .contains(&source)
        {
            cw_primary_cards.insert(
                source.to_owned(),
                String::from_utf8(bytes.clone()).expect("UTF8 primary card"),
            );
        }
        if source == "spec/evaluation-profiles/_generated/cw3-primary-v1.json" {
            cw_primary_manifest =
                Some(String::from_utf8(bytes.clone()).expect("UTF8 primary membership"));
        }
        match source {
            "rules/openfdd/chw-1/card.yaml" => {
                chw_card = Some(String::from_utf8(bytes.clone()).expect("UTF-8 CHW card"));
            }
            "spec/evaluation-profiles/_generated/chw1-aggregate-v1.json" => {
                chw_manifest =
                    Some(String::from_utf8(bytes.clone()).expect("UTF-8 CHW membership"));
            }
            "rules/openfdd/oa-1/card.yaml" => {
                oa_card = Some(String::from_utf8(bytes.clone()).expect("UTF-8 OA card"));
            }
            "spec/evaluation-profiles/registry.json" => {
                oa_registry =
                    Some(String::from_utf8(bytes.clone()).expect("UTF-8 profile registry"));
            }
            _ => (),
        }
        if relative.ends_with("/card.yaml") {
            cards.push(
                serde_json::from_slice::<serde_json::Value>(&bytes)
                    .expect("cards use JSON-compatible YAML"),
            );
        }
    }
    verify_chw_closure(&root, &oa_files);
    for (name, key) in [
        ("definition.json", "definitionSha256"),
        ("authority-index.json", "authorityIndexSha256"),
    ] {
        let path = oa_source.join(name);
        println!("cargo:rerun-if-changed={}", path.display());
        assert_eq!(
            format!("{:x}", Sha256::digest(fs::read(path).unwrap())),
            contract[key].as_str().unwrap(),
            "OA native snapshot drift"
        );
    }
    println!(
        "cargo:rerun-if-changed={}",
        oa_source.join("contract.json").display()
    );
    fs::write(
        PathBuf::from(env::var("OUT_DIR").unwrap()).join("minimum-oa-resources.json"),
        serde_json::to_vec(
            &serde_json::json!({"card":oa_card,"registry":oa_registry,"files":oa_files}),
        )
        .unwrap(),
    )
    .unwrap();
    fs::write(
        PathBuf::from(env::var("OUT_DIR").unwrap()).join("chw1-resources.json"),
        serde_json::to_vec(&serde_json::json!({"card":chw_card,"registry":&oa_registry,"manifest":chw_manifest,"files":&oa_files})).unwrap(),
    ).unwrap();
    fs::write(
        PathBuf::from(env::var("OUT_DIR").unwrap()).join("cw-primary-resources.json"),
        serde_json::to_vec(
            &serde_json::json!({"cards":cw_primary_cards,"registry":&oa_registry,
            "manifest":cw_primary_manifest,"files":&oa_files}),
        )
        .unwrap(),
    )
    .unwrap();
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

fn verify_chw_closure(root: &Path, files: &std::collections::BTreeMap<String, String>) {
    let source = root.join("src/chilled_water/source/_generated");
    let contract_path = source.join("contract.json");
    let authority_path = source.join("authority-index.json");
    for path in [&contract_path, &authority_path] {
        println!("cargo:rerun-if-changed={}", path.display());
    }
    let contract_body = fs::read(contract_path).expect("registered CHW contract");
    assert_eq!(
        format!("{:x}", Sha256::digest(&contract_body)),
        "7523a399c328e6cd31c3f332c9e8280fbb19593aab817d2b29c7aa5ea3523674",
        "registered CHW contract snapshot drift"
    );
    let contract: serde_json::Value = serde_json::from_slice(&contract_body).unwrap();
    let authority_body = fs::read(authority_path).expect("registered CHW authority");
    assert_eq!(
        format!("{:x}", Sha256::digest(&authority_body)),
        contract["authorityIndexSha256"].as_str().unwrap(),
        "registered CHW authority snapshot drift"
    );
    verify_source_tooling(root, &contract);
    let authority: serde_json::Value = serde_json::from_slice(&authority_body).unwrap();
    for item in authority["files"].as_array().unwrap() {
        let name = item["path"].as_str().unwrap();
        let historical = contract["historicalAuthoringSchemaRef"]["path"].as_str() == Some(name)
            || contract["historicalTestRefs"]
                .as_array()
                .unwrap()
                .iter()
                .any(|item| item["path"].as_str() == Some(name));
        if historical {
            let mut path = root.join("bundle");
            for part in Path::new(name).components() {
                path.push(part.as_os_str());
                assert!(!path.is_symlink(), "historical CHW witness alias: {name}");
            }
        }
        assert_eq!(
            files.get(name).map(String::as_str),
            item["sha256"].as_str(),
            "missing/stale CHW authority: {name}"
        );
        if let Some(relative) = name.strip_prefix("packages/rust/crates/oba-rules/") {
            let path = root.join(relative);
            println!("cargo:rerun-if-changed={}", path.display());
            assert_eq!(
                format!(
                    "{:x}",
                    Sha256::digest(fs::read(path).expect("compiled CHW helper"))
                ),
                item["sha256"].as_str().unwrap(),
                "compiled Rust helper differs from CHW authority: {name}"
            );
        }
    }
}

fn verify_source_tooling(root: &Path, contract: &serde_json::Value) {
    for item in contract["currentSourceToolingRefs"].as_array().unwrap() {
        let name = item["path"].as_str().unwrap();
        let relative = name
            .strip_prefix("packages/rust/crates/oba-rules/")
            .unwrap();
        let mut path = root.to_path_buf();
        for part in Path::new(relative).components() {
            assert!(
                matches!(part, Component::Normal(_)),
                "unsafe source-tooling path"
            );
            path.push(part.as_os_str());
            assert!(!path.is_symlink(), "CHW source-tooling alias");
        }
        println!("cargo:rerun-if-changed={}", path.display());
        assert_eq!(
            format!(
                "{:x}",
                Sha256::digest(fs::read(path).expect("CHW source tooling"))
            ),
            item["sha256"].as_str().unwrap(),
            "CHW source-tooling guard differs"
        );
    }
}
