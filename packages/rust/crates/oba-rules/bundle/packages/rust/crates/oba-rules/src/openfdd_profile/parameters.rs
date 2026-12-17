use super::{
    binding::{registry, scalar},
    error::{Error, Result},
    literals::{self, Literal},
    numeric::Numeric,
};
use serde_json::Value;
use std::collections::BTreeMap;
pub(crate) struct Parameters {
    pub wire: BTreeMap<String, f64>,
    pub confirmation: Numeric,
    pub mode_rows: usize,
    pub startup_rows: usize,
    pub explicit_canonical: Vec<String>,
    pub explicit_wire: Vec<String>,
    pub poll_seconds: f64,
    pub confirmation_literal: Literal,
    pub effective_confirmation_seconds: f64,
    pub fixed_constants: Value,
}
impl Parameters {
    pub fn get(&self, key: &str) -> f64 {
        self.wire[key]
    }
}
pub(crate) fn resolve(profile: &Value, overrides: Option<&Value>) -> Result<Parameters> {
    let empty = serde_json::Map::new();
    let supplied = match overrides {
        None | Some(Value::Null) => &empty,
        Some(v) => v.as_object().ok_or_else(|| {
            Error::new("invalid_parameter", "Expected numerical override object").at("/params")
        })?,
    };
    let metadata = profile["parameters"].as_object().expect("metadata");
    let mut wire = BTreeMap::new();
    let mut explicit = std::collections::BTreeSet::new();
    for p in metadata.values() {
        let key = p["wireKey"].as_str().expect("wire key");
        if key != "poll_seconds argument" {
            wire.insert(
                key.to_string(),
                scalar(&p["source"]["default"]).expect("default"),
            );
        }
    }
    let mut poll = scalar(&metadata["pollSeconds"]["canonicalDefault"]).expect("poll");
    for (key, value) in supplied {
        let path = format!("/params/{key}");
        let invalid = || Error::new("invalid_parameter", "Invalid canonical SI override").at(&path);
        let p = metadata.get(key).ok_or_else(invalid)?;
        let mut number = scalar(value).ok_or_else(invalid)?;
        if number < scalar(&p["canonicalMin"]).expect("min")
            || number > scalar(&p["canonicalMax"]).expect("max")
        {
            return Err(invalid());
        }
        let wk = p["wireKey"].as_str().expect("wire key");
        explicit.insert(wk.to_string());
        if key == "pollSeconds" {
            poll = number;
            continue;
        }
        number = match p["adapter"].as_str() {
            Some("multiply1000") => literals::flow(number),
            Some("divide60") => literals::confirmation(number).map(|v| v.0),
            _ => Ok(number),
        }
        .map_err(|_| invalid())?;
        if number < scalar(&p["source"]["min"]).expect("min")
            || number > scalar(&p["source"]["max"]).expect("max")
        {
            return Err(invalid());
        }
        wire.insert(wk.into(), number);
    }
    if explicit.contains("mix_tol") {
        for key in [
            "eps_mat", "eps_oat", "eps_rat", "eps_sat", "eps_ccet", "eps_cclt", "eps_hcet",
            "eps_hclt",
        ] {
            if !explicit.contains(key) {
                wire.insert(key.into(), wire["mix_tol"]);
            }
        }
    }
    if explicit.contains("supply_tol") && !explicit.contains("eps_sat") {
        wire.insert("eps_sat".into(), wire["supply_tol"]);
    }
    let defaults = &registry()["runtimeDefaults"];
    let constants = &profile["internalConstants"];
    let get = |key: &str| {
        scalar(&constants[key])
            .or_else(|| scalar(&defaults[key]))
            .unwrap_or(0.0)
    };
    let startup = get("STARTUP_DELAY_MIN");
    let mode = get("MODE_DELAY_MIN").max(startup);
    let effective_confirmation_seconds = wire["confirm_min"] * 60.0;
    let confirmation_literal = Literal::from_f64(effective_confirmation_seconds)?;
    let confirmation = confirmation_literal.numeric()?;
    let fixed_constants = profile["internalConstants"].clone();
    Ok(Parameters {
        explicit_canonical: supplied.keys().cloned().collect(),
        explicit_wire: explicit
            .iter()
            .filter(|k| k.as_str() != "poll_seconds argument")
            .cloned()
            .collect(),
        poll_seconds: poll,
        confirmation_literal,
        effective_confirmation_seconds,
        fixed_constants,
        wire,
        confirmation,
        mode_rows: ((mode * 60.0 / poll).ceil() as usize).max(1),
        startup_rows: ((startup * 60.0 / poll).ceil() as usize).max(1),
    })
}
pub(crate) fn fan_threshold(p: &Parameters) -> Result<f64> {
    Numeric::parse("100.0")?
        .sub(&Literal::from_f64(p.get("eps_vfd_spd"))?.numeric()?)?
        .to_f64()
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;
    #[test]
    fn explicit_master_children_preserve_presence() {
        let profile = registry()["rules"]
            .as_array()
            .unwrap()
            .iter()
            .find(|v| v["sourceRuleId"] == "FC8")
            .unwrap();
        let original = resolve(profile, None).unwrap();
        let empty = resolve(profile, Some(&json!({}))).unwrap();
        assert_eq!(original.wire, empty.wire);
        let p = resolve(
            profile,
            Some(&json!({"mixedAirError":3,"supplyAirError":4})),
        )
        .unwrap();
        assert_eq!(p.get("eps_mat"), 3.0);
        assert_eq!(p.get("eps_sat"), 4.0);
        // Binding metadata supplies the names; no computed predicate oracle is involved.
        let metadata = profile["parameters"].as_object().unwrap();
        let master = metadata
            .iter()
            .find(|(_, v)| v["wireKey"] == "mix_tol")
            .map(|(k, _)| k)
            .unwrap();
        let mut params = serde_json::Map::new();
        params.insert(master.clone(), json!(2));
        let fanout = resolve(profile, Some(&Value::Object(params))).unwrap();
        assert_eq!(fanout.get("eps_mat"), 2.0);
        assert_eq!(fanout.get("eps_sat"), 2.0);
        let mut both = serde_json::Map::new();
        both.insert(master.clone(), json!(2));
        both.insert("mixedAirError".into(), json!(3));
        both.insert("supplyAirError".into(), json!(4));
        let children = resolve(profile, Some(&Value::Object(both))).unwrap();
        assert_eq!(children.get("eps_mat"), 3.0);
        assert_eq!(children.get("eps_sat"), 4.0);
    }
}
