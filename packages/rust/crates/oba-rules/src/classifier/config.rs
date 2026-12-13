use super::ClassifierError;
use serde_json::Value;
use std::collections::BTreeSet;

pub(super) enum Operand {
    Constant(f64),
    Column(String),
}
pub(super) enum Mode {
    Supplied(String),
    Derived {
        heat: Operand,
        cool: Operand,
        damper: Operand,
        low: Operand,
        high: f64,
    },
}
pub(super) struct Binding {
    pub proof: String,
    pub threshold: f64,
    pub command_proof: bool,
    pub mode: Mode,
    pub columns: BTreeSet<String>,
}
pub(super) fn pointer(parent: &str, name: &str) -> String {
    format!("{parent}/{}", name.replace('~', "~0").replace('/', "~1"))
}
fn keys(value: &Value, path: &str, allowed: &[&str], errors: &mut Vec<String>) {
    if let Some(object) = value.as_object() {
        for name in object
            .keys()
            .filter(|name| !allowed.contains(&name.as_str()))
        {
            errors.push(pointer(path, name));
        }
    } else {
        errors.push(path.into());
    }
}
fn column(value: &Value, path: &str, errors: &mut Vec<String>) {
    if !value.as_str().is_some_and(|name| !name.is_empty()) {
        errors.push(path.into());
    }
}
fn percent(value: &Value) -> bool {
    value
        .as_f64()
        .is_some_and(|v| v.is_finite() && (0. ..=100.).contains(&v))
}
fn coil(value: &Value, path: &str, errors: &mut Vec<String>) {
    let installed = value["installed"].as_bool();
    let names = if installed == Some(false) {
        &["installed"][..]
    } else {
        &["installed", "commandColumn"][..]
    };
    keys(value, path, names, errors);
    if installed.is_none() {
        errors.push(pointer(path, "installed"));
    }
    if installed == Some(true) {
        column(
            &value["commandColumn"],
            &pointer(path, "commandColumn"),
            errors,
        );
    }
}
fn endpoint(value: &Value, path: &str, errors: &mut Vec<String>) {
    let Some(object) = value.as_object() else {
        errors.push(path.into());
        return;
    };
    let has_column = value.get("column").is_some();
    let has_constant = value.get("constantPercent").is_some();
    if object.len() != 1 || has_column == has_constant {
        errors.push(path.into());
        return;
    }
    if has_column {
        column(&value["column"], &pointer(path, "column"), errors);
    }
    if has_constant && !percent(&value["constantPercent"]) {
        errors.push(pointer(path, "constantPercent"));
    }
}
impl Binding {
    pub fn parse(value: &Value) -> Result<Self, ClassifierError> {
        let mut errors = vec![];
        let mode = value["mode"].as_str();
        let topology = value["topology"].as_str();
        let mut allowed = vec!["contractVersion", "mode", "fanProof"];
        if mode == Some("supplied") {
            allowed.push("stateColumn");
        }
        if !matches!(mode, Some("supplied" | "derived")) {
            allowed.extend([
                "stateColumn",
                "topology",
                "heatingCoil",
                "coolingCoil",
                "damperColumn",
                "maxReturnAirPosition",
                "minimumOutdoorAirPosition",
            ]);
        }
        if mode == Some("derived") {
            allowed.extend(["topology", "heatingCoil", "coolingCoil", "damperColumn"]);
            match topology {
                Some("return_fan") => allowed.push("maxReturnAirPosition"),
                Some("relief_common") => allowed.push("minimumOutdoorAirPosition"),
                Some("relief_separate_minimum") => {}
                _ => {
                    allowed.extend(["maxReturnAirPosition", "minimumOutdoorAirPosition"]);
                    errors.push("/topology".into());
                }
            }
        }
        keys(value, "", &allowed, &mut errors);
        if value["contractVersion"] != "g36-mzvav-state-1" {
            errors.push("/contractVersion".into());
        }
        if !matches!(mode, Some("supplied" | "derived")) {
            errors.push("/mode".into());
        }
        let proof = &value["fanProof"];
        keys(
            proof,
            "/fanProof",
            &["source", "column", "threshold"],
            &mut errors,
        );
        let source = proof["source"].as_str();
        if !matches!(source, Some("status" | "command")) {
            errors.push("/fanProof/source".into());
        }
        column(&proof["column"], "/fanProof/column", &mut errors);
        if !proof["threshold"].as_f64().is_some_and(f64::is_finite)
            || (source == Some("command") && !percent(&proof["threshold"]))
        {
            errors.push("/fanProof/threshold".into());
        }
        if mode == Some("supplied") {
            column(&value["stateColumn"], "/stateColumn", &mut errors);
        }
        if mode == Some("derived") {
            coil(&value["heatingCoil"], "/heatingCoil", &mut errors);
            coil(&value["coolingCoil"], "/coolingCoil", &mut errors);
            column(&value["damperColumn"], "/damperColumn", &mut errors);
            match topology {
                Some("return_fan") => endpoint(
                    &value["maxReturnAirPosition"],
                    "/maxReturnAirPosition",
                    &mut errors,
                ),
                Some("relief_common") => endpoint(
                    &value["minimumOutdoorAirPosition"],
                    "/minimumOutdoorAirPosition",
                    &mut errors,
                ),
                _ => {}
            }
        }
        if let Some(path) = errors.into_iter().min() {
            return Err(ClassifierError::new("invalid_configuration", path));
        }
        let mut columns = BTreeSet::new();
        let mut bind_column = |value: &Value| {
            let name = value.as_str().unwrap().to_string();
            columns.insert(name.clone());
            Operand::Column(name)
        };
        let proof_name = proof["column"].as_str().unwrap().to_string();
        let mode = if mode == Some("supplied") {
            bind_column(&value["stateColumn"]);
            Mode::Supplied(value["stateColumn"].as_str().unwrap().into())
        } else {
            let mut bind_coil = |value: &Value| {
                if value["installed"] == true {
                    bind_column(&value["commandColumn"])
                } else {
                    Operand::Constant(0.)
                }
            };
            let heat = bind_coil(&value["heatingCoil"]);
            let cool = bind_coil(&value["coolingCoil"]);
            let damper = bind_column(&value["damperColumn"]);
            let (endpoint, high) = match topology.unwrap() {
                "return_fan" => (Some(&value["maxReturnAirPosition"]), 0.),
                "relief_common" => (Some(&value["minimumOutdoorAirPosition"]), 100.),
                _ => (None, 100.),
            };
            let low = match endpoint {
                None => Operand::Constant(0.),
                Some(e) => {
                    if let Some(v) = e["constantPercent"].as_f64() {
                        Operand::Constant(v)
                    } else {
                        bind_column(&e["column"])
                    }
                }
            };
            Mode::Derived {
                heat,
                cool,
                damper,
                low,
                high,
            }
        };
        columns.insert(proof_name.clone());
        Ok(Self {
            proof: proof_name,
            threshold: proof["threshold"].as_f64().unwrap(),
            command_proof: source == Some("command"),
            mode,
            columns,
        })
    }
}
