//! Compile-owned metadata, not user-supplied evaluation logic.
use super::error::{Error, Result};
use serde_json::Value;
use std::{collections::BTreeMap, sync::LazyLock};
pub const PROFILE_ID: &str = "openfdd-postgres-16b34032-v1";
pub const BINDINGS_SHA256: &str =
    "98c7a79a737e4007161885124b1c82629a5ae1ab4c02ac950c6cc622222b2bd6";
static REGISTRY: LazyLock<Value> = LazyLock::new(|| {
    serde_json::from_str(include_str!("bindings.json")).expect("compile-owned registry JSON")
});
pub(crate) fn registry() -> &'static Value {
    &REGISTRY
}
fn bad(path: &str) -> Error {
    Error::new(
        "invalid_card",
        "Card does not match immutable source binding",
    )
    .at(path)
}
pub fn bind(card: &Value) -> Result<&'static Value> {
    let id = card
        .get("id")
        .and_then(Value::as_str)
        .ok_or_else(|| bad("/card/id"))?;
    let profile = registry()["rules"]
        .as_array()
        .expect("registry rules")
        .iter()
        .find(|v| v["cardId"].as_str() == Some(id))
        .ok_or_else(|| Error::new("unsupported_profile", "Unknown Source rule").at("/card/id"))?;
    let expected = serde_json::json!({"profile":{"id":PROFILE_ID,"sourceRuleId":profile["sourceRuleId"],"pollSecondsParameter":"pollSeconds"}});
    if card["family"] != "openfdd" || card["pipeline"] != expected {
        return Err(bad("/card/pipeline"));
    }
    for (kind, key) in [
        ("required", "requiredColumns"),
        ("optional", "optionalColumns"),
    ] {
        let roles = card["roles"][kind]
            .as_array()
            .ok_or_else(|| bad("/card/roles"))?;
        let expected = profile[key].as_array().expect("registry columns");
        if roles.len() != expected.len() {
            return Err(bad("/card/roles"));
        }
        let mut units = BTreeMap::new();
        for role in roles {
            let name = role["name"].as_str().ok_or_else(|| bad("/card/roles"))?;
            if units.insert(name, &role["unit"]).is_some() {
                return Err(bad("/card/roles"));
            }
        }
        for name in expected {
            let name = name.as_str().expect("column");
            let key = format!("wire.{name}");
            if units.get(name).copied() != Some(&profile["operands"][&key]["canonicalUnit"]) {
                return Err(bad("/card/roles"));
            }
        }
    }
    let parameters = card["parameters"]
        .as_array()
        .ok_or_else(|| bad("/card/parameters"))?;
    let expected = profile["parameters"]
        .as_object()
        .expect("registry parameters");
    if parameters.len() != expected.len() {
        return Err(bad("/card/parameters"));
    }
    let mut names = std::collections::BTreeSet::new();
    for p in parameters {
        let name = p["name"].as_str().ok_or_else(|| bad("/card/parameters"))?;
        let e = expected.get(name).ok_or_else(|| bad("/card/parameters"))?;
        if !names.insert(name) || p["unit"] != e["canonicalUnit"] {
            return Err(bad("/card/parameters"));
        }
        for (k, ek) in [
            ("default", "canonicalDefault"),
            ("min", "canonicalMin"),
            ("max", "canonicalMax"),
        ] {
            if scalar(&p[k]) != scalar(&e[ek]) || scalar(&p[k]).is_none() {
                return Err(bad(&format!("/card/parameters/{name}")));
            }
        }
    }
    Ok(profile)
}
pub(crate) fn scalar(v: &Value) -> Option<f64> {
    v.as_number()
        .and_then(|v| v.as_f64())
        .filter(|v| v.is_finite())
}
