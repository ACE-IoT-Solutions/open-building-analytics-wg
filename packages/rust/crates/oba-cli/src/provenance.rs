//! Exact repository corpus hashing; no numerical evaluation.
use std::{
    fs,
    path::{Path, PathBuf},
};
pub fn corpus_digest(root: &Path) -> Result<String, Box<dyn std::error::Error>> {
    use sha2::{Digest, Sha256};
    let mut paths: Vec<PathBuf> = walkdir::WalkDir::new(root.join("spec"))
        .into_iter()
        .filter_map(Result::ok)
        .filter(|e| e.file_type().is_file())
        .map(|e| e.path().to_path_buf())
        .collect();
    for entry in walkdir::WalkDir::new(root.join("rules"))
        .into_iter()
        .filter_map(Result::ok)
    {
        if entry.file_name() == "card.yaml" {
            paths.push(entry.path().to_path_buf());
            for folder in ["vectors", "native-vectors"] {
                paths.extend(
                    walkdir::WalkDir::new(entry.path().parent().unwrap().join(folder))
                        .into_iter()
                        .filter_map(Result::ok)
                        .filter(|e| e.file_type().is_file())
                        .map(|e| e.path().to_path_buf()),
                );
            }
        }
    }
    let suffixes = [
        "py", "sql", "rs", "R", "r", "axon", "fan", "xeto", "mo", "cxf", "toml",
    ];
    let excluded = [
        "target",
        "node_modules",
        "__pycache__",
        ".venv",
        "build",
        "dist",
        ".Rcheck",
        "pkg",
        "data",
    ];
    paths.extend(
        walkdir::WalkDir::new(root.join("packages/rust"))
            .into_iter()
            .filter_map(Result::ok)
            .filter(|e| {
                e.file_type().is_file()
                    && e.path()
                        .extension()
                        .and_then(|x| x.to_str())
                        .is_some_and(|x| suffixes.contains(&x))
                    && !e
                        .path()
                        .components()
                        .any(|c| excluded.iter().any(|x| c.as_os_str() == *x))
            })
            .map(|e| e.path().to_path_buf()),
    );
    for name in [
        "packages/rust/crates/oba-rules/src/aircx/data/conditions.json",
        "packages/rust/crates/oba-rules/src/aircx/data/binding.json",
        "packages/rust/crates/oba-rules/src/aircx/data/defaults.json",
        "packages/rust/crates/oba-rules/src/openfdd_profile/bindings.json",
        "packages/rust/crates/oba-rules/src/openfdd_profile/provenance.json",
        "Cargo.toml",
        "Cargo.lock",
        "conformance/provenance.py",
        "conformance/results.schema.json",
        "conformance/aircx.py",
        "conformance/economizer.py",
        "conformance/vpacc.py",
        "conformance/reset_trim.py",
        "conformance/unitary_fcu.py",
        "conformance/unitary_fcu_scoped.py",
        "conformance/_generated/unitary_fcu_scoped_authority.json",
        "conformance/_generated/unitary_fcu_authority.json",
        "conformance/schedule_runtime.py",
        "conformance/schedule_runtime_authority.json",
    ] {
        if root.join(name).is_file() {
            paths.push(root.join(name));
        }
    }
    for folder in [
        "packages/rust/crates/oba-rules/src/source_screening/bindings",
        "packages/rust/crates/oba-rules/src/economizer_screening",
        "packages/rust/crates/oba-rules/src/unitary_fcu",
        "packages/rust/crates/oba-rules/src/schedule_runtime",
        "docs/evidence/vpacc-rich-hand-contracts/_generated",
        "docs/evidence/vpacc-rich-supplement/_generated",
    ] {
        for entry in walkdir::WalkDir::new(root.join(folder))
            .into_iter()
            .filter_map(Result::ok)
            .filter(|entry| {
                entry.file_type().is_file()
                    && entry.path().extension().is_some_and(|ext| ext == "json")
            })
        {
            paths.push(entry.path().to_path_buf());
        }
    }
    paths.extend(
        walkdir::WalkDir::new(root.join("packages/rust/crates/oba-rules/bundle"))
            .into_iter()
            .filter_map(Result::ok)
            .filter(|entry| entry.file_type().is_file())
            .map(|entry| entry.path().to_path_buf()),
    );
    let inventory = fs::read(root.join("conformance/schedule_runtime_authority.json"))?;
    if format!("{:x}", Sha256::digest(&inventory))
        != "8b7ac80b6180bd2283f142be5d03fb661dbf3ad1fa49b326064b0e23b2f628be"
    {
        return Err("Schedule authority inventory checksum mismatch".into());
    }
    let pins: std::collections::BTreeMap<String, String> = serde_json::from_slice(&inventory)?;
    for (name, expected) in pins {
        let path = root.join(name);
        if format!("{:x}", Sha256::digest(fs::read(&path)?)) != expected {
            return Err(format!("Schedule authority checksum mismatch: {}", path.display()).into());
        }
        paths.push(path);
    }
    let inventory = fs::read(root.join("conformance/_generated/unitary_fcu_authority.json"))?;
    if format!("{:x}", Sha256::digest(&inventory))
        != "2f0c339cdeffc85b758475bd1b5a07261be2b2fc437fdda0cb97b1b6aa5a5384"
    {
        return Err("FCU authority inventory checksum mismatch".into());
    }
    let authority: serde_json::Value = serde_json::from_slice(&inventory)?;
    let pins = authority["pins"]
        .as_object()
        .ok_or("Missing FCU authority pins")?;
    for (name, expected) in pins {
        let path = root.join(name);
        if format!("{:x}", Sha256::digest(fs::read(&path)?))
            != expected.as_str().ok_or("Invalid FCU authority pin")?
        {
            return Err(format!("FCU authority checksum mismatch: {}", path.display()).into());
        }
        paths.push(path);
    }
    let inventory =
        fs::read(root.join("conformance/_generated/unitary_fcu_scoped_authority.json"))?;
    if format!("{:x}", Sha256::digest(&inventory))
        != "d93cd84d5a21b72d97c71ebbd767ad3cbed9c40e9c3100cbaada39623a459e01"
    {
        return Err("Scoped FCU authority inventory checksum mismatch".into());
    }
    let pins: std::collections::BTreeMap<String, String> = serde_json::from_slice(&inventory)?;
    for (name, expected) in pins {
        let path = root.join(name);
        if format!("{:x}", Sha256::digest(fs::read(&path)?)) != expected {
            return Err(
                format!("Scoped FCU authority checksum mismatch: {}", path.display()).into(),
            );
        }
        paths.push(path);
    }
    paths.sort();
    paths.dedup();
    let mut digest = Sha256::new();
    for path in paths {
        if path.components().any(|c| c.as_os_str() == "__pycache__") {
            continue;
        }
        digest.update(
            path.strip_prefix(root)?
                .to_string_lossy()
                .replace('\\', "/")
                .as_bytes(),
        );
        digest.update([0]);
        digest.update(fs::read(&path)?);
        digest.update([0]);
    }
    Ok(format!("{:x}", digest.finalize()))
}
