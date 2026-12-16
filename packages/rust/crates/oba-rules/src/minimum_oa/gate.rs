//! Fixed named raw metadata and build-verified authority admission, before payload access.
use super::{error::unavailable, json, Result, PROFILE};
use serde_json::{json, Value};
const IMPLEMENTATION: &str = "packages/rust/crates/oba-rules/src/minimum_oa/mod.rs";
const RESOURCE_INDEX: &str = include_str!(concat!(env!("OUT_DIR"), "/minimum-oa-resources.json"));
const CONTRACT: &str = include_str!("source/_generated/contract.json");
const DEFINITION: &str = include_str!("source/_generated/definition.json");
const AUTHORITY: &str = include_str!("source/_generated/authority-index.json");
const LANGUAGES: [&str; 6] = ["python", "rust", "sql", "r", "axon", "cdl"];
fn strict(text: &str) -> Option<Value> {
    // First enforce duplicate/Unicode/depth rules without arbitrary-precision object coercion.
    json::parse(text.as_bytes()).ok()?;
    // Ordinary private-number-marker objects remain objects in this reviewed projection.
    crate::json_transport::from_str(text).ok()
}
fn admitted() -> Option<()> {
    let resources = strict(RESOURCE_INDEX)?;
    let card = strict(resources.get("card")?.as_str()?)?;
    let implementation = card.get("implementations")?.get("rust")?;
    let profiles = implementation.get("profiles")?.as_object()?;
    let record = profiles.get(PROFILE)?;
    let status = record.get("status")?.as_str()?;
    if !matches!(status, "implemented" | "verified") {
        return None;
    }
    let contract = strict(CONTRACT)?;
    let definition = strict(DEFINITION)?;
    for (key, expected) in definition.as_object()? {
        if card.get(key) != Some(expected) {
            return None;
        }
    }
    for language in LANGUAGES {
        let global = card.get("implementations")?.get(language)?;
        if global.get("status")?.as_str()? != "not_implemented" || !global.get("path")?.is_null() {
            return None;
        }
    }
    let reference = json!({"path":contract.get("manifestPath")?,"sha256":contract.get("qualifiedManifestSha256")?});
    let expected = json!({"schemaVersion":"oba-profile-capability-v2","profileId":PROFILE,
        "outputContractId":contract.get("outputContractId")?,"conformanceLevel":1,
        "status":status,"path":IMPLEMENTATION,"authorityId":contract.get("authorityId")?,
        "membershipManifest":reference});
    if record != &expected || profiles.len() != 1 {
        return None;
    }
    let registry = strict(resources.get("registry")?.as_str()?)?;
    if registry.get("schemaVersion")?.as_str()? != "oba-profile-registry-v1"
        || registry.get("profiles")?.get(PROFILE)? != &reference
    {
        return None;
    }
    let files = resources.get("files")?.as_object()?;
    // This digest covers the entire exact qualified postimage, not only availability.
    if files.get(contract.get("manifestPath")?.as_str()?)?
        != contract.get("qualifiedManifestSha256")?
    {
        return None;
    }
    let authority = strict(AUTHORITY)?;
    for item in authority.get("files")?.as_array()? {
        if files.get(item.get("path")?.as_str()?)? != item.get("sha256")? {
            return None;
        }
    }
    Some(())
}
pub(super) fn ensure_available() -> Result<()> {
    admitted().ok_or_else(unavailable)
}
