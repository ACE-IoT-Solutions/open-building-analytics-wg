//! Public NUL-equipment amendment; otherwise unchanged reviewed explicit source roles and exact UTC microseconds, without frame inference.
use super::{
    json::{closed, finite, required, Node},
    Error, Result, PROFILE, RULE,
};
use crate::openfdd_profile::clock;
pub(super) const ROLES: [&str; 7] = [
    "mixed_air_temperature",
    "return_air_temperature",
    "outdoor_air_intake_temperature",
    "outdoor_air_intake_minimum",
    "supply_fan_operating_status",
    "supply_fan_command",
    "operating_status",
];
pub(super) type Row = [Option<f64>; 7];
pub(super) struct Input {
    pub equipment: String,
    pub ticks: Vec<i128>,
    pub rows: Vec<Row>,
}
fn fail(path: &str, text: &str) -> Error {
    Error::new("binding", path, text)
}
fn nonempty<'a>(node: &'a Node, path: &str) -> Result<&'a str> {
    node.string()
        .filter(|s| !s.is_empty())
        .ok_or_else(|| fail(path, "Expected explicit evidence/identity text"))
}
fn bindings(root: &Node) -> Result<(String, [bool; 7])> {
    let bound = required(root, "binding", "binding", "/binding")?;
    closed(
        bound,
        &["equipmentId", "roles", "physicalQualification"],
        &[],
        "binding",
        "/binding",
    )?;
    let equipment = required(bound, "equipmentId", "binding", "/binding/equipmentId")?
        .string()
        .filter(|value| !value.is_empty() && !value.contains('\0'))
        .ok_or_else(|| {
            fail(
                "/binding/equipmentId",
                "Equipment identity must be nonempty text without NUL.",
            )
        })?
        .to_owned();
    let roles = required(bound, "roles", "binding", "/binding/roles")?;
    closed(roles, &ROLES, &[], "binding", "/binding/roles")?;
    let mut present = [false; 7];
    for (index, role) in ROLES.iter().enumerate() {
        let path = format!("/binding/roles/{role}");
        let record = required(roles, role, "binding", &path)?;
        closed(record, &["column", "sourceUnit"], &[], "binding", &path)?;
        let column = required(record, "column", "binding", &path)?;
        let unit = match index {
            0..=2 => "DEG_C",
            3 => "PERCENT",
            _ => "boolean",
        };
        if required(record, "sourceUnit", "binding", &path)?.string() != Some(unit) {
            return Err(fail(&path, "Expected exact source unit"));
        }
        present[index] = if column.string() == Some(*role) {
            true
        } else if index >= 3 && matches!(column, Node::Null) {
            false
        } else {
            return Err(fail(
                &path,
                "Expected identity role or explicit optional unbound",
            ));
        };
    }
    let physical = required(
        bound,
        "physicalQualification",
        "binding",
        "/binding/physicalQualification",
    )?;
    let fields = [
        "fixtureOrSite",
        "mixingBoxId",
        "mixingTopologyEvidence",
        "temperatureStationEvidence",
        "supplyFanEvidence",
        "resolvedProofProvenance",
    ];
    closed(
        physical,
        &fields,
        &[],
        "binding",
        "/binding/physicalQualification",
    )?;
    if !matches!(
        physical.get("fixtureOrSite").and_then(Node::string),
        Some("synthetic-hand-fixture" | "site-qualified")
    ) {
        return Err(fail(
            "/binding/physicalQualification/fixtureOrSite",
            "Unknown physical evidence kind",
        ));
    }
    for field in fields.iter().skip(1) {
        let path = format!("/binding/physicalQualification/{field}");
        nonempty(required(physical, field, "binding", &path)?, &path)?;
    }
    Ok((equipment, present))
}
fn tick(token: &str, path: &str) -> Result<i128> {
    let invalid = || Error::new("clock", path, "Invalid exact ISO/offset/calendar clock");
    if !token.is_ascii() {
        return Err(invalid());
    }
    let (local, offset) = if let Some(local) = token.strip_suffix('Z') {
        (local, 0_i128)
    } else {
        if token.len() < 25 {
            return Err(invalid());
        }
        let cut = token.len() - 6;
        let suffix = &token[cut..];
        if !matches!(suffix.as_bytes()[0], b'+' | b'-')
            || suffix.as_bytes()[3] != b':'
            || !suffix[1..3].bytes().all(|b| b.is_ascii_digit())
            || !suffix[4..].bytes().all(|b| b.is_ascii_digit())
        {
            return Err(invalid());
        }
        let hour: i128 = suffix[1..3].parse().map_err(|_| invalid())?;
        let minute: i128 = suffix[4..].parse().map_err(|_| invalid())?;
        if hour > 14 || minute > 59 || hour == 14 && minute != 0 {
            return Err(invalid());
        }
        let sign = if suffix.starts_with('-') { -1 } else { 1 };
        (&token[..cut], sign * (hour * 60 + minute) * 60_000_000)
    };
    if local.len() < 19 {
        return Err(invalid());
    }
    if local.len() != 19 {
        let fraction = local[19..].strip_prefix('.').ok_or_else(invalid)?;
        if fraction.is_empty()
            || fraction.len() > 6
            || !fraction.bytes().all(|b| b.is_ascii_digit())
        {
            return Err(invalid());
        }
    }
    let local_tick = clock::parse_utc(&format!("{local}Z")).map_err(|_| invalid())?;
    let result = local_tick.checked_sub(offset).ok_or_else(invalid)?;
    let minimum = clock::parse_utc("0001-01-01T00:00:00Z").map_err(|_| invalid())?;
    let maximum = clock::parse_utc("9999-12-31T23:59:59.999999Z").map_err(|_| invalid())?;
    if result < minimum || result > maximum {
        return Err(invalid());
    }
    Ok(result)
}
fn clocks(node: &Node) -> Result<Vec<i128>> {
    let values = node
        .array()
        .ok_or_else(|| Error::new("clock", "/timestampUtc", "Expected explicit clock array"))?;
    let mut ticks = Vec::with_capacity(values.len());
    for (index, node) in values.iter().enumerate() {
        let path = format!("/timestampUtc/{index}");
        let token = node
            .string()
            .ok_or_else(|| Error::new("clock", &path, "Expected ISO text"))?;
        let value = tick(token, &path)?;
        if ticks.last().is_some_and(|last| value <= *last) {
            return Err(Error::new(
                "clock_order",
                &path,
                "Normalized clocks must strictly increase",
            ));
        }
        ticks.push(value);
    }
    Ok(ticks)
}
fn columns(node: &Node, present: &[bool; 7], count: usize) -> Result<Vec<Row>> {
    let needed: Vec<_> = ROLES
        .iter()
        .zip(present)
        .filter_map(|(r, yes)| yes.then_some(*r))
        .collect();
    closed(node, &needed, &[], "columns", "/columns")?;
    for (index, role) in ROLES.iter().enumerate() {
        if present[index] {
            let path = format!("/columns/{role}");
            if node
                .get(role)
                .and_then(Node::array)
                .is_none_or(|values| values.len() != count)
            {
                return Err(Error::new(
                    "column_length",
                    &path,
                    "Column length must equal clocks",
                ));
            }
        }
    }
    let mut rows = vec![[None; 7]; count];
    for (column, role) in ROLES.iter().enumerate() {
        if !present[column] {
            continue;
        }
        let values = node
            .get(role)
            .and_then(Node::array)
            .ok_or_else(|| Error::new("columns", "/columns", "Expected bound array"))?;
        for (index, value) in values.iter().enumerate() {
            rows[index][column] = if matches!(value, Node::Null) {
                None
            } else {
                Some(finite(
                    value,
                    "numeric_cell",
                    &format!("/columns/{role}/{index}"),
                )?)
            };
        }
    }
    Ok(rows)
}
pub(super) fn prepare(root: &Node) -> Result<Input> {
    closed(
        root,
        &[
            "profileId",
            "ruleId",
            "binding",
            "parameterization",
            "timestampUtc",
            "columns",
        ],
        &[],
        "request_shape",
        "",
    )?;
    if root.get("profileId").and_then(Node::string) != Some(PROFILE)
        || root.get("ruleId").and_then(Node::string) != Some(RULE)
    {
        return Err(Error::new(
            "rule_identity",
            "",
            "Expected exact OA-1 identity",
        ));
    }
    let (equipment, present) = bindings(root)?;
    let ticks = clocks(required(root, "timestampUtc", "clock", "/timestampUtc")?)?;
    let rows = columns(
        required(root, "columns", "columns", "/columns")?,
        &present,
        ticks.len(),
    )?;
    Ok(Input {
        equipment,
        ticks,
        rows,
    })
}
