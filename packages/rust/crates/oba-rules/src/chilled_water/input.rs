//! Original-input admission paths retained independently of later group sort/conversion.
use super::{
    binding::{self, Bindings},
    json::{self, Node},
    Error, Result, PROFILE, RULE,
};
use crate::openfdd_profile::clock;
use std::collections::HashSet;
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
pub(super) struct Row {
    pub tick: i128,
    pub cells: [Option<f64>; 9],
}
pub(super) struct AdmittedRow {
    pub source: Option<String>,
    pub row: Row,
    pub paths: [String; 9],
}
pub(super) struct Input {
    pub si: bool,
    pub batch: bool,
    pub bindings: Bindings,
    pub rows: Vec<AdmittedRow>,
}
fn array<'a>(node: &'a Node, code: &'static str, path: &str) -> Result<&'a [Node]> {
    node.array()
        .ok_or_else(|| Error::new(code, path, "Expected explicit array."))
}
pub(super) fn prepare(root: &Node) -> Result<Input> {
    let batch = match root.get("adapter").and_then(Node::string) {
        Some("source-history-v1") => true,
        Some("bound-series-v1") => false,
        _ => {
            return Err(Error::new(
                "request_shape",
                "/adapter",
                "Unknown history adapter.",
            ))
        }
    };
    let mut fields = vec![
        "profileId",
        "ruleId",
        "adapter",
        "units",
        "parameterization",
    ];
    fields.extend(if batch {
        vec!["bindings", "rows"]
    } else {
        vec!["binding", "timestampUtc", "columns"]
    });
    json::closed(root, &fields, &[], "request_shape", "")?;
    for (key, expected) in [("profileId", PROFILE), ("ruleId", RULE)] {
        if root.get(key).and_then(Node::string) != Some(expected) {
            return Err(Error::new(
                "request_identity",
                &format!("/{key}"),
                "Payload identity differs from fixed named profile.",
            ));
        }
    }
    let si = match root.get("units").and_then(Node::string) {
        Some("source-units-v1") => false,
        Some("canonical-si-v1") => true,
        _ => {
            return Err(Error::new(
                "request_shape",
                "/units",
                "Expected explicit unit context.",
            ))
        }
    };
    let mut bindings = Bindings::new();
    if batch {
        for (i, node) in array(root.get("bindings").unwrap(), "binding", "/bindings")?
            .iter()
            .enumerate()
        {
            let location = format!("/bindings/{i}");
            let value = binding::prepare(node, si, &location)?;
            if bindings.insert(value.source.clone(), value).is_some() {
                return Err(Error::new(
                    "binding",
                    &format!("{location}/sourceEquipmentId"),
                    "Duplicate source binding key.",
                ));
            }
        }
    } else {
        let value = binding::prepare(root.get("binding").unwrap(), si, "/binding")?;
        bindings.insert(value.source.clone(), value);
    }
    let mut records = Vec::new();
    if batch {
        for (i, node) in array(root.get("rows").unwrap(), "columns", "/rows")?
            .iter()
            .enumerate()
        {
            records.push((i, node.clone()));
        }
    } else {
        let columns = root.get("columns").unwrap();
        json::closed(columns, &ROLES, &[], "columns", "/columns")?;
        let clocks = array(
            root.get("timestampUtc").unwrap(),
            "timestamp",
            "/timestampUtc",
        )?;
        for role in ROLES {
            if array(
                columns.get(role).unwrap(),
                "columns",
                &format!("/columns/{role}"),
            )?
            .len()
                != clocks.len()
            {
                return Err(Error::new(
                    "columns",
                    &format!("/columns/{role}"),
                    "Expected equal-length source column.",
                ));
            }
        }
        let identity = bindings.keys().next().unwrap();
        for (i, token) in clocks.iter().enumerate() {
            let mut values = vec![
                (
                    "equipment_id".into(),
                    identity
                        .as_ref()
                        .map_or(Node::Null, |s| Node::String(s.clone())),
                ),
                ("timestamp_utc".into(), token.clone()),
            ];
            for role in ROLES {
                values.push((
                    role.into(),
                    columns.get(role).unwrap().array().unwrap()[i].clone(),
                ));
            }
            records.push((i, Node::Object(values)));
        }
    }
    let (mut seen, mut rows, mut previous) =
        (HashSet::new(), Vec::with_capacity(records.len()), None);
    let mut row_fields = vec!["equipment_id", "timestamp_utc"];
    row_fields.extend(ROLES);
    for (i, node) in records {
        let path = format!("/rows/{i}");
        if batch {
            json::closed(&node, &row_fields, &[], "columns", &path)?;
        }
        let source = binding::identity(
            node.get("equipment_id").unwrap(),
            &format!("{path}/equipment_id"),
        )?;
        let selected = bindings.get(&source).ok_or_else(|| {
            Error::new(
                "binding",
                &format!("{path}/equipment_id"),
                "No explicit qualification for source key.",
            )
        })?;
        let time_path = if batch {
            format!("{path}/timestamp_utc")
        } else {
            format!("/timestampUtc/{i}")
        };
        let token = node
            .get("timestamp_utc")
            .and_then(Node::string)
            .ok_or_else(|| Error::new("timestamp", &time_path, "Expected exact UTC token."))?;
        let tick = clock::parse_utc(token)
            .map_err(|e| Error::new("timestamp", &time_path, e.to_string()))?;
        if !seen.insert((source.clone(), tick)) || !batch && previous.is_some_and(|p| tick <= p) {
            return Err(Error::new(
                "timestamp",
                &time_path,
                "Expected unique clocks and increasing bound series.",
            ));
        }
        previous = Some(tick);
        let mut cells = [None; 9];
        let paths = std::array::from_fn(|j| {
            if batch {
                format!("{path}/{}", ROLES[j])
            } else {
                format!("/columns/{}/{i}", ROLES[j])
            }
        });
        for (j, role) in ROLES.iter().enumerate() {
            let value = node.get(role).unwrap();
            if !matches!(value, Node::Null) {
                cells[j] = Some(json::finite(value, "numeric_cell", &paths[j])?);
            }
            if cells[j].is_some() && !selected.bound[j] {
                return Err(Error::new(
                    "columns",
                    &paths[j],
                    "Explicitly unbound role must contain NULL.",
                ));
            }
        }
        rows.push(AdmittedRow {
            source,
            row: Row { tick, cells },
            paths,
        });
    }
    Ok(Input {
        si,
        batch,
        bindings,
        rows,
    })
}
