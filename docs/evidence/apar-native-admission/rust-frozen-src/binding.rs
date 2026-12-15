//! Parse only the frozen APAR binding vocabulary, with no ontology inference.

use super::types::{numeric, pointer, AparError};
use serde_json::{Map, Value};

#[derive(Clone, Debug, PartialEq)]
pub(super) enum Endpoint {
    Constant(f64),
    Column(String),
}

#[derive(Clone, Debug, Default, PartialEq)]
pub(super) struct Commands {
    pub heating: Option<String>,
    pub cooling: Option<String>,
    pub mixing: Option<String>,
    pub minimum: Option<Endpoint>,
}

#[derive(Clone, Debug)]
pub(super) enum ModeSource {
    Derived(Commands),
    Supplied(String),
}

#[derive(Clone, Debug)]
pub(super) struct Binding {
    pub equipment: String,
    pub occupancy: String,
    pub tolerances: [f64; 3],
    pub commands: Commands,
    pub mode: ModeSource,
}

fn object<'a>(
    value: &'a Value,
    path: &str,
    keys: &[&str],
) -> Result<&'a Map<String, Value>, AparError> {
    let data = value
        .as_object()
        .ok_or_else(|| AparError::config(path, "Expected an object"))?;
    for key in data.keys() {
        if !keys.contains(&key.as_str()) {
            return Err(AparError::config(&pointer(path, key), "Unknown field"));
        }
    }
    Ok(data)
}

fn text(value: &Value, path: &str) -> Result<String, AparError> {
    value
        .as_str()
        .filter(|value| !value.is_empty())
        .map(str::to_owned)
        .ok_or_else(|| AparError::config(path, "Expected a nonempty string"))
}

fn exact(value: &Value, expected: &str, path: &str) -> Result<(), AparError> {
    if value.as_str() != Some(expected) {
        return Err(AparError::config(path, "Unsupported binding identity"));
    }
    Ok(())
}

fn tolerances(value: &Value, path: &str) -> Result<[f64; 3], AparError> {
    object(value, path, &["heating", "cooling", "mixing"])?;
    let mut result = [0.0; 3];
    for (index, name) in ["heating", "cooling", "mixing"].iter().enumerate() {
        result[index] = numeric(&value[name])
            .filter(|v| *v >= 0.0 && *v < 0.5)
            .ok_or_else(|| {
                AparError::config(&pointer(path, name), "Tolerance must be in [0,0.5)")
            })?;
    }
    Ok(result)
}

fn endpoint(value: &Value, path: &str) -> Result<Endpoint, AparError> {
    let data = object(value, path, &["constant", "column"])?;
    if data.len() != 1 {
        return Err(AparError::config(
            path,
            "Declare one minimum endpoint source",
        ));
    }
    if let Some(value) = data.get("constant") {
        return numeric(value)
            .filter(|v| *v >= 0.0 && *v < 100.0)
            .map(Endpoint::Constant)
            .ok_or_else(|| AparError::config(path, "Constant minimum must be in [0,100)"));
    }
    text(&value["column"], path).map(Endpoint::Column)
}

fn commands(value: &Value, path: &str, derived: bool) -> Result<Commands, AparError> {
    let keys = [
        "heatingColumn",
        "coolingColumn",
        "mixingColumn",
        "minimumMixingCommand",
    ];
    let mut allowed = keys.to_vec();
    if derived {
        allowed.push("kind");
    }
    let data = object(value, path, &allowed)?;
    let mut result = Commands::default();
    for (name, slot) in [
        ("heatingColumn", &mut result.heating),
        ("coolingColumn", &mut result.cooling),
        ("mixingColumn", &mut result.mixing),
    ] {
        if derived || data.contains_key(name) {
            *slot = Some(text(&value[name], &pointer(path, name))?);
        }
    }
    if derived || data.contains_key("minimumMixingCommand") {
        result.minimum = Some(endpoint(
            &value["minimumMixingCommand"],
            &pointer(path, "minimumMixingCommand"),
        )?);
    }
    Ok(result)
}

impl Binding {
    pub fn parse(value: &Value, expected: [f64; 3]) -> Result<Self, AparError> {
        object(
            value,
            "",
            &[
                "classifierId",
                "equipmentId",
                "topology",
                "occupancyColumn",
                "tolerances",
                "commands",
                "mode",
            ],
        )?;
        exact(
            &value["classifierId"],
            "oba-apar-context-v1",
            "/classifierId",
        )?;
        if value["topology"].as_str() != Some("single-duct-hydronic-ahu") {
            return Err(AparError::new(
                "unsupported_topology",
                "/topology",
                "Expected both hydronic coils in one single-duct AHU",
            ));
        }
        let equipment = text(&value["equipmentId"], "/equipmentId")?;
        let occupancy = text(&value["occupancyColumn"], "/occupancyColumn")?;
        let actual = tolerances(&value["tolerances"], "/tolerances")?;
        if actual != expected {
            return Err(AparError::config(
                "/tolerances",
                "Binding and resolved classifier tolerances differ",
            ));
        }
        let predicate = commands(&value["commands"], "/commands", false)?;
        let mode = match value["mode"]["kind"].as_str() {
            Some("derived") => ModeSource::Derived(commands(&value["mode"], "/mode", true)?),
            Some("supplied") => {
                object(&value["mode"], "/mode", &["kind", "column", "provenance"])?;
                let provenance = &value["mode"]["provenance"];
                object(
                    provenance,
                    "/mode/provenance",
                    &["classifierId", "policyId", "tolerances"],
                )?;
                exact(
                    &provenance["classifierId"],
                    "oba-apar-context-v1",
                    "/mode/provenance/classifierId",
                )?;
                exact(
                    &provenance["policyId"],
                    "oba-apar-table-v1",
                    "/mode/provenance/policyId",
                )?;
                if tolerances(&provenance["tolerances"], "/mode/provenance/tolerances")? != expected
                {
                    return Err(AparError::config(
                        "/mode/provenance/tolerances",
                        "Supplied classifier tolerances differ",
                    ));
                }
                ModeSource::Supplied(text(&value["mode"]["column"], "/mode/column")?)
            }
            _ => return Err(AparError::config("/mode/kind", "Unknown context source")),
        };
        if let ModeSource::Derived(classifier) = &mode {
            for (name, current, source) in [
                ("heatingColumn", &predicate.heating, &classifier.heating),
                ("coolingColumn", &predicate.cooling, &classifier.cooling),
                ("mixingColumn", &predicate.mixing, &classifier.mixing),
            ] {
                if current.is_some() && current != source {
                    return Err(AparError::config(
                        &pointer("/commands", name),
                        "Classifier and predicate sources differ",
                    ));
                }
            }
            if predicate.minimum.is_some() && predicate.minimum != classifier.minimum {
                return Err(AparError::config(
                    "/commands/minimumMixingCommand",
                    "Classifier and predicate minimum sources differ",
                ));
            }
        }
        Ok(Self {
            equipment,
            occupancy,
            tolerances: actual,
            commands: predicate,
            mode,
        })
    }
}
