//! Actual compiled physical cards/authority only, no caller root or descriptor.
use super::{error::unavailable, json, Result, PROFILE, RULES};
use serde_json::{json, Value};
use sha2::{Digest, Sha256};
const CONTRACT: &str = include_str!("source/_generated/contract.json");
const AUTHORITY: &str = include_str!("source/_generated/authority-index.json");
include!("source/_generated/compiled.rs");
const RESOURCES: &str = include_str!(concat!(env!("OUT_DIR"), "/cw-primary-resources.json"));
fn sha(bytes: &[u8]) -> String {
    format!("{:x}", Sha256::digest(bytes))
}
fn strict(raw: &str) -> Option<Value> {
    json::parse(raw.as_bytes()).ok()
}
fn admitted(resources: &Value) -> Option<()> {
    if sha(CONTRACT.as_bytes()) != CONTRACT_SHA {
        return None;
    }
    let contract = strict(CONTRACT)?;
    if contract.get("profileId")?.as_str()? != PROFILE || contract.get("ruleIds")? != &json!(RULES)
    {
        return None;
    }
    let expected = contract.get("qualifiedCards")?.as_array()?;
    if expected.len() != RULES.len() {
        return None;
    }
    let cards = resources.get("cards")?.as_object()?;
    for (id, item) in RULES.iter().zip(expected) {
        let body = cards.get(item.get("path")?.as_str()?)?.as_str()?;
        let card = strict(body)?;
        if card.get("id")?.as_str() != Some(*id) {
            return None;
        }
        if card
            .get("pipeline")?
            .get("condenserWaterPrimary")?
            .get("profileId")?
            .as_str()?
            != PROFILE
        {
            return None;
        }
        let root = card.get("implementations")?.get("rust")?;
        let cap = root.get("profiles")?.get(PROFILE)?;
        if cap.get("status")?.as_str()? != "implemented"
            || cap.get("path")?.as_str()?
                != "packages/rust/crates/oba-rules/src/condenser_water/mod.rs"
            || cap.get("profileId")?.as_str()? != PROFILE
            || cap.get("conformanceLevel")?.as_u64()? != 2
            || cap.get("seriesSemantics")?.as_str()? != "source-screening-booleans"
            || root.get("status")?.as_str()? != "not_implemented"
            || sha(body.as_bytes()) != item.get("sha256")?.as_str()?
        {
            return None;
        }
    }
    let reference = contract.get("qualifiedMembership")?;
    let registry = strict(resources.get("registry")?.as_str()?)?;
    if registry.as_object()?.len() != 2
        || registry.get("schemaVersion")?.as_str()? != "oba-profile-registry-v1"
        || registry.get("profiles")?.get(PROFILE)? != reference
    {
        return None;
    }
    let body = resources.get("manifest")?.as_str()?;
    if sha(body.as_bytes()) != reference.get("sha256")?.as_str()? {
        return None;
    }
    let manifest = strict(body)?;
    if manifest.get("profileId")?.as_str()? != PROFILE
        || manifest.get("availability")?.as_str()? != "qualified"
    {
        return None;
    }
    if sha(AUTHORITY.as_bytes()) != contract.get("authorityIndexSha256")?.as_str()? {
        return None;
    }
    let authority = strict(AUTHORITY)?;
    let files = resources.get("files")?.as_object()?;
    let mut seen = std::collections::BTreeSet::new();
    for item in authority.get("files")?.as_array()? {
        let path = item.get("path")?.as_str()?;
        if !seen.insert(path) || files.get(path)? != item.get("sha256")? {
            return None;
        }
    }
    if seen.len() as u64 != contract.get("authorityCount")?.as_u64()? {
        return None;
    }
    Some(())
}
pub(super) fn ensure_available() -> Result<()> {
    strict(RESOURCES)
        .as_ref()
        .and_then(admitted)
        .ok_or_else(unavailable)
}
