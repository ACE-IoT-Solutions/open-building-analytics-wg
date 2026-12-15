use super::{
    error::{Error, Result},
    literals,
    numeric::Numeric,
};
use serde_json::{Map, Value};
use std::collections::BTreeMap;
pub fn err(code: &str, path: &str) -> Error {
    Error::new(code, "Invalid candidate argument").at(path)
}
pub fn escape(s: &str) -> String {
    s.replace('~', "~0").replace('/', "~1")
}
pub fn metadata(id: usize) -> &'static Value {
    static DEFINITIONS: std::sync::OnceLock<[Value; 6]> = std::sync::OnceLock::new();
    &DEFINITIONS.get_or_init(|| std::array::from_fn(|index| parse_metadata(index + 1)))[id - 1]
}
fn parse_metadata(id: usize) -> Value {
    let text = match id {
        1 => include_str!("metadata/ECON-1.json"),
        2 => include_str!("metadata/ECON-2.json"),
        3 => include_str!("metadata/ECON-3.json"),
        4 => include_str!("metadata/ECON-4.json"),
        5 => include_str!("metadata/ECON-5.json"),
        _ => include_str!("metadata/ECON-6.json"),
    };
    serde_json::from_str(text).expect("pinned metadata")
}
pub struct Params {
    pub values: BTreeMap<String, f64>,
    pub timer: Numeric,
    pub startup: usize,
    pub proof: bool,
}
impl Params {
    pub fn get(&self, k: &str) -> f64 {
        self.values[k]
    }
}
pub fn params(meta: &Value, arg: Option<&Value>) -> Result<Params> {
    let empty = Map::new();
    let supplied = match arg {
        None | Some(Value::Null) => &empty,
        Some(v) => v
            .as_object()
            .ok_or_else(|| err("invalid_parameter", "/params"))?,
    };
    let controls = meta["tuningCatalog"]["parameters"].as_object().unwrap();
    let mut values = BTreeMap::new();
    for (k, v) in controls {
        let key = if k == "confirm_min" {
            "confirmationSeconds"
        } else {
            k
        };
        let scale = if k == "confirm_min" { 60.0 } else { 1.0 };
        values.insert(key.to_owned(), v["default"].as_f64().unwrap() * scale);
    }
    values.insert("pollSeconds".into(), 300.0);
    for (key, value) in supplied {
        if key == "require_operational_gate" && supplied.contains_key("require_run_proof") {
            continue;
        }
        let k = if key == "require_operational_gate" {
            "require_run_proof"
        } else {
            key
        };
        let path = format!("/params/{}", escape(key));
        if !values.contains_key(k) {
            return Err(err("invalid_parameter", &path));
        }
        let x = value
            .as_f64()
            .filter(|x| x.is_finite())
            .ok_or_else(|| err("invalid_parameter", &path))?;
        let (low, high) = if k == "pollSeconds" {
            (1.0, 86400.0)
        } else {
            let src = if k == "confirmationSeconds" {
                "confirm_min"
            } else {
                k
            };
            let scale = if src == "confirm_min" { 60.0 } else { 1.0 };
            (
                controls[src]["min"].as_f64().unwrap() * scale,
                controls[src]["max"].as_f64().unwrap() * scale,
            )
        };
        if x < low || x > high {
            return Err(err("invalid_parameter", &path));
        }
        if key != "require_operational_gate" || !supplied.contains_key("require_run_proof") {
            values.insert(k.into(), x);
        }
    }
    let timer = literals::confirmation(values["confirmationSeconds"])
        .and_then(|(_, l)| l.numeric())
        .map_err(|_| err("invalid_parameter", "/params/confirmationSeconds"))?;
    Ok(Params {
        startup: (600.0 / values["pollSeconds"]).ceil().max(1.0) as usize,
        proof: values["require_run_proof"] >= 0.5,
        values,
        timer,
    })
}
pub struct Binding {
    pub equipment: String,
    pub roles: Vec<String>,
}
fn meaningful(v: Option<&Value>) -> bool {
    v.and_then(Value::as_str)
        .is_some_and(|s| !s.trim().is_empty())
}
fn exact(v: &Value, keys: &[&str], path: &str) -> Result<()> {
    let m = v.as_object().ok_or_else(|| err("invalid_binding", path))?;
    if m.len() != keys.len() || keys.iter().any(|k| !m.contains_key(*k)) {
        return Err(err("invalid_binding", path));
    }
    Ok(())
}
pub fn binding(id: usize, meta: &Value, v: &Value, weather: Option<&Value>) -> Result<Binding> {
    let p = "/economizerBinding";
    let m = v.as_object().ok_or_else(|| err("invalid_binding", p))?;
    for key in m.keys() {
        if ![
            "equipmentId",
            "sourceRoleColumns",
            "resolvedProofProvenance",
            "weatherAssociation",
            "preheatCoilBinding",
        ]
        .contains(&key.as_str())
        {
            return Err(err("invalid_binding", &format!("{p}/{}", escape(key))));
        }
    }
    if !meaningful(m.get("equipmentId")) {
        return Err(err("invalid_binding", &format!("{p}/equipmentId")));
    }
    let equipment = v["equipmentId"].as_str().unwrap().to_owned();
    let rp = &v["resolvedProofProvenance"];
    let q = format!("{p}/resolvedProofProvenance");
    exact(rp, &["role", "basis"], &q)?;
    if rp["role"] != "operating_status" || !meaningful(rp.get("basis")) {
        return Err(err("invalid_binding", &q));
    }
    let q = format!("{p}/weatherAssociation");
    if id == 3 || id == 6 {
        let w = &v["weatherAssociation"];
        exact(w, &["siteId", "historyEquipmentId", "source"], &q)?;
        if !meaningful(w.get("siteId"))
            || !meaningful(w.get("source"))
            || w["historyEquipmentId"] != equipment
        {
            return Err(err("invalid_binding", &q));
        }
    } else if m.contains_key("weatherAssociation") || weather.is_some_and(|w| !w.is_null()) {
        return Err(err("invalid_binding", &q));
    }
    let q = format!("{p}/preheatCoilBinding");
    if id == 5 {
        let b = &v["preheatCoilBinding"];
        exact(
            b,
            &[
                "coilId",
                "heatingCommandRole",
                "leavingAirTemperatureRole",
                "sameCoil",
                "evidenceRef",
            ],
            &q,
        )?;
        if !meaningful(b.get("coilId"))
            || !meaningful(b.get("evidenceRef"))
            || b["sameCoil"] != true
            || b["heatingCommandRole"] != "heating_valve_position_command"
            || b["leavingAirTemperatureRole"] != "preheat_heating_coil_outlet_air_temperature"
        {
            return Err(err("invalid_binding", &q));
        }
    } else if m.contains_key("preheatCoilBinding") {
        return Err(err("invalid_binding", &q));
    }
    let roles = v["sourceRoleColumns"]
        .as_object()
        .ok_or_else(|| err("invalid_binding", &format!("{p}/sourceRoleColumns")))?;
    let required = meta["registry"]["required_roles"].as_array().unwrap();
    let optional = meta["registry"]["optional_roles"].as_array().unwrap();
    for role in required {
        if roles.get(role.as_str().unwrap()) != Some(role) {
            return Err(err(
                "invalid_binding",
                &format!("{p}/sourceRoleColumns/{}", role.as_str().unwrap()),
            ));
        }
    }
    for (k, val) in roles {
        if val.as_str() != Some(k)
            || !required
                .iter()
                .chain(optional)
                .any(|r| r.as_str() == Some(k))
        {
            return Err(err(
                "invalid_binding",
                &format!("{p}/sourceRoleColumns/{}", escape(k)),
            ));
        }
    }
    Ok(Binding {
        equipment,
        roles: roles.keys().cloned().collect(),
    })
}
