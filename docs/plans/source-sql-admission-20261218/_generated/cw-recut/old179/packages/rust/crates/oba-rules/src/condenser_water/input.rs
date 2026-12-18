//! Exact commissioned numeric history; no supplied fault/operating-state input.
use super::{json, units, Error, Result, PROFILE};
use serde_json::{Map, Value};
pub(super) type Columns = Vec<(String, Vec<Option<f64>>)>;
pub(super) struct History {
    pub equipment: String,
    pub stamps: Vec<String>,
    pub ticks: Vec<i64>,
    pub columns: Columns,
    pub weather_ticks: Vec<i64>,
    pub weather: Columns,
    pub binding_resolved: bool,
}
fn blank(c: char) -> bool {
    matches!(c as u32,9..=13|32|133|160|5760|8192..=8202|8232|8233|8239|8287|12288)
}
fn text<'a>(value: &'a Value, path: &str) -> Result<&'a str> {
    value
        .as_str()
        .filter(|s| !s.is_empty() && !s.chars().all(blank))
        .ok_or_else(|| {
            Error::new(
                "binding",
                path,
                "Nonblank Unicode physical identity/evidence required.",
            )
        })
}
fn clocks(value: &Value, path: &str) -> Result<(Vec<String>, Vec<i64>)> {
    let values = value
        .as_array()
        .ok_or_else(|| Error::new("clock", path, "Expected UTC clock array."))?;
    let mut stamps = Vec::with_capacity(values.len());
    let mut ticks = Vec::with_capacity(values.len());
    for (i, value) in values.iter().enumerate() {
        let failure = || {
            Error::new(
                "clock",
                &format!("{path}/{i}"),
                "Expected strictly increasing exact UTC clock.",
            )
        };
        let stamp = value.as_str().ok_or_else(failure)?;
        let tick = crate::openfdd_profile::clock::parse_utc(stamp).map_err(|_| failure())?;
        let tick = i64::try_from(tick).map_err(|_| failure())?;
        if ticks.last().is_some_and(|previous| tick <= *previous) {
            return Err(failure());
        }
        stamps.push(stamp.to_owned());
        ticks.push(tick);
    }
    Ok((stamps, ticks))
}
fn binding(value: &Value, canonical: bool) -> Result<(String, bool, &Map<String, Value>)> {
    json::closed(
        value,
        &[
            "equipmentId",
            "analysisBoundaryRef",
            "sourceEquipmentType",
            "resolvedProofBinding",
            "roles",
        ],
        "binding",
        "/binding",
    )?;
    let equipment = text(&value["equipmentId"], "/binding/equipmentId")?.to_owned();
    text(
        &value["analysisBoundaryRef"],
        "/binding/analysisBoundaryRef",
    )?;
    if value["sourceEquipmentType"] != "CHILLER" {
        return Err(Error::new(
            "binding",
            "/binding/sourceEquipmentType",
            "Fixed source analysis context is CHILLER.",
        ));
    }
    let proof = &value["resolvedProofBinding"];
    json::closed(
        proof,
        &["resolved", "evidenceRef"],
        "binding",
        "/binding/resolvedProofBinding",
    )?;
    let resolved = proof["resolved"].as_bool().ok_or_else(|| {
        Error::new(
            "binding",
            "/binding/resolvedProofBinding/resolved",
            "Expected explicit binding-resolution flag.",
        )
    })?;
    text(
        &proof["evidenceRef"],
        "/binding/resolvedProofBinding/evidenceRef",
    )?;
    let roles = value["roles"]
        .as_object()
        .filter(|v| v.keys().all(|key| units::ROLES.contains(&key.as_str())))
        .ok_or_else(|| {
            Error::new(
                "binding",
                "/binding/roles",
                "Expected exact named source-role bindings.",
            )
        })?;
    for (role, item) in roles {
        let path = format!("/binding/roles/{role}");
        json::closed(
            item,
            &[
                "pointId",
                "equipmentId",
                "relationship",
                "valueUnit",
                "observedUnit",
                "evidenceRef",
            ],
            "binding",
            &path,
        )?;
        for name in ["pointId", "equipmentId", "observedUnit", "evidenceRef"] {
            text(&item[name], &format!("{path}/{name}"))?;
        }
        let relation = item["relationship"]
            .as_str()
            .filter(|v| ["this-equipment", "feeding-equipment", "external-weather"].contains(v))
            .ok_or_else(|| {
                Error::new(
                    "binding",
                    &format!("{path}/relationship"),
                    "Unknown explicit physical relationship.",
                )
            })?;
        if relation == "this-equipment" && item["equipmentId"] != equipment {
            return Err(Error::new(
                "binding",
                &format!("{path}/equipmentId"),
                "Own-point identity differs from bound equipment.",
            ));
        }
        match units::kind(role) {
            Some((si, source, _)) if item["valueUnit"] != if canonical { si } else { source } => {
                return Err(Error::new(
                    "binding",
                    &format!("{path}/valueUnit"),
                    "Column unit differs from declared SI/source context.",
                ))
            }
            None => {
                text(&item["valueUnit"], &format!("{path}/valueUnit"))?;
                if canonical {
                    return Err(Error::new(
                        "unit_conversion",
                        &format!("{path}/valueUnit"),
                        "No reviewed canonical quantity/unit for this source-only channel.",
                    ));
                }
            }
            _ => {}
        }
    }
    Ok((equipment, resolved, roles))
}
fn cells(
    value: &Value,
    count: usize,
    canonical: bool,
    roles: &Map<String, Value>,
    path: &str,
    weather: bool,
) -> Result<Columns> {
    let columns = value
        .as_object()
        .filter(|v| {
            v.keys().all(|key| {
                units::ROLES.contains(&key.as_str())
                    && (!weather || key.starts_with("weather_service_"))
            })
        })
        .ok_or_else(|| Error::new("columns", path, "Unknown measurement role."))?;
    columns
        .iter()
        .map(|(role, value)| {
            if !roles.contains_key(role) {
                return Err(Error::new(
                    "binding",
                    &format!("/binding/roles/{role}"),
                    "Measurement has no physical binding.",
                ));
            }
            let items = value
                .as_array()
                .filter(|v| v.len() == count)
                .ok_or_else(|| {
                    Error::new(
                        "columns",
                        &format!("{path}/{role}"),
                        "Column length differs from its clock.",
                    )
                })?;
            let cells = items
                .iter()
                .enumerate()
                .map(|(i, item)| {
                    units::convert(role, item, canonical, &format!("{path}/{role}/{i}"))
                })
                .collect::<Result<Vec<_>>>()?;
            Ok((role.clone(), cells))
        })
        .collect()
}
pub(super) fn prepare(root: &Value, selector: &str) -> Result<History> {
    json::closed(
        root,
        &[
            "profileId",
            "ruleId",
            "adapter",
            "units",
            "binding",
            "parameterization",
            "timestampUtc",
            "columns",
            "weather",
        ],
        "request_shape",
        "",
    )?;
    if root["profileId"] != PROFILE
        || root["ruleId"] != selector
        || root["adapter"] != "bound-series-v1"
    {
        return Err(Error::new(
            "request_shape",
            "",
            "Request identity/adapter differs from fixed selected profile.",
        ));
    }
    let canonical = match root["units"].as_str() {
        Some("canonical-si-v1") => true,
        Some("source-units-v1") => false,
        _ => {
            return Err(Error::new(
                "request_shape",
                "/units",
                "Expected explicit source/SI unit context.",
            ))
        }
    };
    let weather = &root["weather"];
    if !weather.is_null() {
        json::closed(
            weather,
            &["timestampUtc", "columns"],
            "request_shape",
            "/weather",
        )?;
    }
    let (equipment, binding_resolved, roles) = binding(&root["binding"], canonical)?;
    for supplied in [&root["columns"], &weather["columns"]] {
        if let Some(columns) = supplied.as_object() {
            for role in columns.keys() {
                if units::ROLES.contains(&role.as_str()) && !roles.contains_key(role) {
                    return Err(Error::new(
                        "binding",
                        &format!("/binding/roles/{role}"),
                        "Measurement has no physical binding.",
                    ));
                }
            }
        }
    }
    let (stamps, ticks) = clocks(&root["timestampUtc"], "/timestampUtc")?;
    let (weather_ticks, weather_columns) = if weather.is_null() {
        (vec![], vec![])
    } else {
        let (_, ticks) = clocks(&weather["timestampUtc"], "/weather/timestampUtc")?;
        let cols = cells(
            &weather["columns"],
            ticks.len(),
            canonical,
            roles,
            "/weather/columns",
            true,
        )?;
        (ticks, cols)
    };
    let columns = cells(
        &root["columns"],
        ticks.len(),
        canonical,
        roles,
        "/columns",
        false,
    )?;
    Ok(History {
        equipment,
        stamps,
        ticks,
        columns,
        weather_ticks,
        weather: weather_columns,
        binding_resolved,
    })
}
