//! Explicit single-equipment hardware/source binding, without automatic ordering.
use super::{
    engine, input,
    json::{self, Node},
    parameters, preflight, Admission, Error, Result, PROFILE,
};
use crate::openfdd_profile::clock;
use serde_json::{json, Value};
const UNITS: [&str; 9] = ["DEG_C", "DEG_C", "1", "1", "1", "A", "kW", "L/s", "1"];
pub(super) fn evaluate(
    selector: &str,
    raw: &[u8],
    binding: &Node,
    admission: Option<&Admission<'_>>,
) -> Result<Value> {
    preflight(selector, admission)?;
    json::closed(
        binding,
        &["hardwareRef", "sourceIdentity", "roles"],
        &[],
        "binding",
        "/binding",
    )?;
    let hardware = binding
        .get("hardwareRef")
        .and_then(Node::string)
        .filter(|s| !s.trim().is_empty() && !s.contains('\0'))
        .ok_or_else(|| {
            Error::new(
                "binding",
                "/binding/hardwareRef",
                "Expected explicit hardware identity",
            )
        })?;
    let identity = input::identity(
        binding.get("sourceIdentity").unwrap(),
        "binding",
        "/binding/sourceIdentity",
    )?;
    let roles = binding.get("roles").unwrap();
    json::closed(roles, &input::ROLES, &[], "binding", "/binding/roles")?;
    for (role, unit) in input::ROLES.iter().zip(UNITS) {
        let path = format!("/binding/roles/{role}");
        let record = roles.get(role).unwrap();
        json::closed(
            record,
            &["sourceColumn", "sourceUnit"],
            &[],
            "binding",
            &path,
        )?;
        if record.get("sourceColumn").and_then(Node::string) != Some(*role)
            || record.get("sourceUnit").and_then(Node::string) != Some(unit)
        {
            return Err(Error::new(
                "binding",
                &path,
                "Expected explicit source binding",
            ));
        }
    }
    let root = json::parse(raw)?;
    let groups = input::prepare(&root)?;
    if groups.len() > 1 || groups.keys().next().is_some_and(|key| *key != identity) {
        return Err(Error::new(
            "binding",
            "/binding/sourceIdentity",
            "Source identity must match exactly",
        ));
    }
    let rows = root.get("rows").and_then(Node::array).unwrap();
    let mut previous = None;
    for row in rows {
        let tick = clock::parse_utc(row.get("timestamp_utc").and_then(Node::string).unwrap())
            .map_err(Error::invariant)?;
        if previous.is_some_and(|p| p >= tick) {
            return Err(Error::new(
                "timestamp",
                "/rows",
                "Bound facade requires increasing clocks",
            ));
        }
        previous = Some(tick);
    }
    let selected = parameters::prepare(&root)?;
    let aggregate = match groups.iter().next() {
        None => Value::Null,
        Some((key, rows)) => engine::evaluate(key, rows, &selected)?,
    };
    Ok(json!({"profileId":PROFILE,"equipmentId":hardware,"aggregate":aggregate}))
}
