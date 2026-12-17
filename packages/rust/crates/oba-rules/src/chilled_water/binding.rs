//! Explicit qualified water-boundary stations and exact units; no inferred proof/topology.
use super::{
    input::ROLES,
    json::{self, Node},
    Error, Result,
};
use std::collections::BTreeMap;
pub(super) const SOURCE_UNITS: [&str; 9] = ["DEG_C", "DEG_C", "1", "1", "1", "A", "kW", "L/s", "1"];
pub(super) const SI_UNITS: [&str; 9] = ["K", "K", "1", "1", "1", "A", "W", "m3/s", "1"];
const EVIDENCE: [&str; 5] = [
    "siteRef",
    "analysisBoundaryRef",
    "temperatureStationEvidence",
    "waterCircuitEvidence",
    "resolvedProofProvenance",
];
pub(super) struct Binding {
    pub hardware: String,
    pub source: Option<String>,
    pub bound: [bool; 9],
}
pub(super) type Bindings = BTreeMap<Option<String>, Binding>;
pub(super) fn identity(node: &Node, path: &str) -> Result<Option<String>> {
    match node {
        Node::Null => Ok(None),
        Node::String(s) if !s.contains('\0') => Ok(Some(s.clone())),
        _ => Err(Error::new(
            "binding",
            path,
            "Expected PostgreSQL text or NULL source identity.",
        )),
    }
}
fn nonblank<'a>(node: &'a Node, path: &str, identity: bool) -> Result<&'a str> {
    node.string()
        .filter(|s| !s.trim().is_empty() && (!identity || !s.contains('\0')))
        .ok_or_else(|| {
            Error::new(
                "binding",
                path,
                "Expected explicit nonblank qualification text.",
            )
        })
}
pub(super) fn prepare(node: &Node, si: bool, path: &str) -> Result<Binding> {
    json::closed(
        node,
        &[
            "hardwareRef",
            "sourceEquipmentId",
            "physicalQualification",
            "roles",
        ],
        &[],
        "binding",
        path,
    )?;
    let hardware = nonblank(
        node.get("hardwareRef").unwrap(),
        &format!("{path}/hardwareRef"),
        true,
    )?
    .to_owned();
    let source = identity(
        node.get("sourceEquipmentId").unwrap(),
        &format!("{path}/sourceEquipmentId"),
    )?;
    let qualification = node.get("physicalQualification").unwrap();
    let mut fields = vec!["qualificationKind"];
    fields.extend(EVIDENCE);
    json::closed(
        qualification,
        &fields,
        &[],
        "binding",
        &format!("{path}/physicalQualification"),
    )?;
    if !matches!(
        qualification
            .get("qualificationKind")
            .and_then(Node::string),
        Some("synthetic-hand-fixture" | "site-reviewed")
    ) {
        return Err(Error::new(
            "binding",
            &format!("{path}/physicalQualification/qualificationKind"),
            "Unknown qualification kind.",
        ));
    }
    for field in EVIDENCE {
        nonblank(
            qualification.get(field).unwrap(),
            &format!("{path}/physicalQualification/{field}"),
            false,
        )?;
    }
    let roles = node.get("roles").unwrap();
    json::closed(roles, &ROLES, &[], "binding", &format!("{path}/roles"))?;
    let units = if si { SI_UNITS } else { SOURCE_UNITS };
    let mut bound = [false; 9];
    for (i, role) in ROLES.iter().enumerate() {
        let location = format!("{path}/roles/{role}");
        let record = roles.get(role).unwrap();
        json::closed(record, &["column", "unit"], &[], "binding", &location)?;
        if record.get("unit").and_then(Node::string) != Some(units[i]) {
            return Err(Error::new(
                "binding",
                &format!("{location}/unit"),
                "Unit differs from explicit request context.",
            ));
        }
        match record.get("column").unwrap() {
            Node::String(value) if value == role => bound[i] = true,
            Node::Null if i >= 2 => (),
            _ => {
                return Err(Error::new(
                    "binding",
                    &format!("{location}/column"),
                    "Expected exact role or optional explicit unbound.",
                ))
            }
        }
    }
    Ok(Binding {
        hardware,
        source,
        bound,
    })
}
