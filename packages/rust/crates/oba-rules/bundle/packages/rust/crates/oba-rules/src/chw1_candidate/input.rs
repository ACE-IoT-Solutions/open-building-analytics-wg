//! Exact source rows and per-group clocks; no physical inference or unit conversion.
use super::{
    json::{self, Node},
    Error, Result,
};
use crate::openfdd_profile::clock;
use std::collections::{BTreeMap, HashSet};
pub(super) const ROLES: [&str; 9] = [
    "supply_chilled_water_temperature",
    "return_chilled_water_temperature",
    "chilled_water_pump_command",
    "pump_operating_status",
    "chiller_operating_status",
    "chiller_electric_current",
    "chiller_electric_power",
    "chilled_water_volume_flow_rate",
    "operating_status",
];
#[derive(Debug)]
pub(super) struct Row {
    pub tick: i128,
    pub cells: [Option<f64>; 9],
}
pub(super) type Groups = BTreeMap<Option<String>, Vec<Row>>;
pub(super) fn identity(node: &Node, code: &'static str, path: &str) -> Result<Option<String>> {
    match node {
        Node::Null => Ok(None),
        Node::String(s) if !s.contains('\0') => Ok(Some(s.clone())),
        _ => Err(Error::new(code, path, "Expected PG text or NULL")),
    }
}
pub(super) fn prepare(root: &Node) -> Result<Groups> {
    json::closed(
        root,
        &["pollSeconds", "sourceTunerOverrides", "rows"],
        &[],
        "request_shape",
        "",
    )?;
    let records = root
        .get("rows")
        .and_then(Node::array)
        .ok_or_else(|| Error::new("request_shape", "/rows", "Expected source row array"))?;
    let mut fields = vec!["equipment_id", "timestamp_utc"];
    fields.extend(ROLES);
    let mut groups = Groups::new();
    let mut seen = HashSet::new();
    for (i, row) in records.iter().enumerate() {
        let path = format!("/rows/{i}");
        json::closed(row, &fields, &[], "columns", &path)?;
        let equipment = identity(
            row.get("equipment_id").unwrap(),
            "equipment_identity",
            &format!("{path}/equipment_id"),
        )?;
        let token = row
            .get("timestamp_utc")
            .and_then(Node::string)
            .ok_or_else(|| {
                Error::new(
                    "timestamp",
                    &format!("{path}/timestamp_utc"),
                    "Expected explicit UTC token",
                )
            })?;
        let tick = clock::parse_utc(token).map_err(|e| {
            Error::new("timestamp", &format!("{path}/timestamp_utc"), e.to_string())
        })?;
        if !seen.insert((equipment.clone(), tick)) {
            return Err(Error::new(
                "timestamp",
                &format!("{path}/timestamp_utc"),
                "Duplicate equipment clock",
            ));
        }
        let mut cells = [None; 9];
        for (j, role) in ROLES.iter().enumerate() {
            let cell = row.get(role).unwrap();
            if !matches!(cell, Node::Null) {
                cells[j] = Some(json::finite(
                    cell,
                    "numeric_cell",
                    &format!("{path}/{role}"),
                )?);
            }
        }
        groups
            .entry(equipment)
            .or_default()
            .push(Row { tick, cells });
    }
    for rows in groups.values_mut() {
        rows.sort_by_key(|row| row.tick);
    }
    Ok(groups)
}
