//! Fixed compiled named resources; no public descriptor, path or environment override.
use super::{error::unavailable, json, Result, PROFILE};
use serde_json::{json, Value};
use sha2::{Digest, Sha256};
const CONTRACT: &str = include_str!("source/_generated/contract.json");
const AUTHORITY: &str = include_str!("source/_generated/authority-index.json");
const CONTRACT_SHA: &str = "fb1445802114ab3f1cf3f0d1442c117baf65b242133db90dd097b66789862e72";
const RESOURCES: &str = include_str!(concat!(env!("OUT_DIR"), "/chw1-resources.json"));
fn sha(bytes: &[u8]) -> String {
    format!("{:x}", Sha256::digest(bytes))
}
fn strict(text: &str) -> Option<Value> {
    json::parse(text.as_bytes()).ok()?;
    crate::json_transport::from_str(text).ok()
}
fn admitted(resources: &Value) -> Option<()> {
    // Actual fixed card missing/unavailable remains a refusal before caller payload access.
    let card_body = resources.get("card")?.as_str()?;
    if sha(CONTRACT.as_bytes()) != CONTRACT_SHA {
        return None;
    }
    let contract = strict(CONTRACT)?;
    if sha(AUTHORITY.as_bytes()) != contract.get("authorityIndexSha256")?.as_str()?
        || sha(card_body.as_bytes()) != contract.get("qualifiedCardSha256")?.as_str()?
    {
        return None;
    }
    let card = strict(card_body)?;
    let capability = card
        .get("implementations")?
        .get("rust")?
        .get("profiles")?
        .get(PROFILE)?;
    if capability.get("status")?.as_str()? != "implemented"
        || capability.get("path")? != contract.get("implementationPaths")?.get("rust")?
    {
        return None;
    }
    let reference = json!({"path":contract.get("manifestPath")?,"sha256":contract.get("qualifiedManifestSha256")?});
    let registry = strict(resources.get("registry")?.as_str()?)?;
    if registry.as_object()?.len() != 2 {
        return None;
    }
    if registry.get("schemaVersion")?.as_str()? != "oba-profile-registry-v1"
        || registry.get("profiles")?.get(PROFILE)? != &reference
    {
        return None;
    }
    let manifest_body = resources.get("manifest")?.as_str()?;
    if sha(manifest_body.as_bytes()) != contract.get("qualifiedManifestSha256")?.as_str()? {
        return None;
    }
    let manifest = strict(manifest_body)?;
    if manifest.get("profileId")?.as_str()? != PROFILE
        || manifest.get("availability")?.as_str()? != "qualified"
    {
        return None;
    }
    let ids = manifest
        .get("cases")?
        .as_array()?
        .iter()
        .map(|c| c.get("caseId").cloned())
        .collect::<Option<Vec<_>>>()?;
    if &Value::Array(ids) != contract.get("caseIds")? {
        return None;
    }
    let files = resources.get("files")?.as_object()?;
    let authority = strict(AUTHORITY)?;
    let mapping = contract.get("canonicalRoleMappingRef")?;
    if !authority.get("files")?.as_array()?.iter().any(|item| {
        item.get("path") == mapping.get("path") && item.get("sha256") == mapping.get("sha256")
    }) {
        return None;
    }
    let mut seen = std::collections::HashSet::new();
    for item in authority.get("files")?.as_array()? {
        let path = item.get("path")?.as_str()?;
        if !seen.insert(path) || files.get(path)? != item.get("sha256")? {
            return None;
        }
    }
    Some(())
}
pub(super) fn ensure_available() -> Result<()> {
    strict(RESOURCES)
        .as_ref()
        .and_then(admitted)
        .ok_or_else(unavailable)
}
#[cfg(test)]
pub(super) fn from_root(root: &std::path::Path) -> Result<()> {
    // Lab-only actual filesystem reader. This is not an installed/extracted SDK proof.
    fn resource(root: &std::path::Path, path: &str) -> Option<Vec<u8>> {
        use std::path::{Component, Path};
        let relative = Path::new(path);
        if !relative
            .components()
            .all(|c| matches!(c, Component::Normal(_)))
        {
            return None;
        }
        let target = root.join(relative);
        let resolved = target.canonicalize().ok()?;
        if !resolved.starts_with(root.canonicalize().ok()?) {
            return None;
        }
        std::fs::read(resolved).ok()
    }
    let read = || -> Option<Value> {
        let contract = strict(CONTRACT)?;
        let authority = strict(AUTHORITY)?;
        let mut files = serde_json::Map::new();
        for item in authority.get("files")?.as_array()? {
            let path = item.get("path")?.as_str()?;
            files.insert(path.into(), Value::String(sha(&resource(root, path)?)));
        }
        let text = |path: &str| String::from_utf8(resource(root, path)?).ok();
        Some(
            json!({"card":text(contract.get("cardPath")?.as_str()?)?,"registry":text("spec/evaluation-profiles/registry.json")?,"manifest":text(contract.get("manifestPath")?.as_str()?)?,"files":files}),
        )
    };
    read().as_ref().and_then(admitted).ok_or_else(unavailable)
}
