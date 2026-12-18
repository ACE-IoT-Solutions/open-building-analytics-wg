use crate::aircx::native::shape::{check_schema, schedule};
use crate::aircx::native::{
    clock::{self, Clock},
    numeric, Result,
};
use serde_json::{json, Value};
use std::collections::{BTreeMap, BTreeSet};
pub const PROFILE: &str = "oba-aircx-pnnl27338-corrected-v1";
pub struct Run {
    pub id: String,
    pub group: String,
    pub spec: Value,
    pub binding: Value,
    pub rows: Vec<Value>,
    pub clocks: Vec<Clock>,
    pub parameters: BTreeMap<String, f64>,
    pub evidence: Value,
}
impl Run {
    pub fn p(&self, k: &str) -> f64 {
        self.parameters[k]
    }
    pub fn daily(&self) -> bool {
        self.spec["resultKind"] == "local-date"
    }
    pub fn collector(&self) -> &str {
        self.spec["collectorIds"][0].as_str().unwrap()
    }
}
pub fn escape(s: &str) -> String {
    s.replace('~', "~0").replace('/', "~1")
}
fn fail(code: &'static str, path: impl Into<String>) -> crate::aircx::native::Failure {
    (code, path.into())
}
pub struct Configuration {
    spec: Value,
    group: String,
    columns: BTreeSet<String>,
    timezone: Option<tz::TimeZone>,
    parameters: BTreeMap<String, f64>,
    evidence: Value,
}
/// Validate static binding and controls without an observation frame.
pub fn configure(id: &str, b: &Value, params: Option<&Value>) -> Result<Configuration> {
    let specs: Value = serde_json::from_str(include_str!("../data/conditions.json")).unwrap();
    let spec = specs
        .get(id)
        .ok_or_else(|| fail("unsupported_profile", "/conditionId"))?
        .clone();
    if !b.is_object() {
        return Err(fail("invalid_configuration", "/binding"));
    }
    let group = spec["groupId"].as_str().unwrap();
    let schema: Value = serde_json::from_str(include_str!("../data/binding.json")).unwrap();
    let mut issues = vec![];
    for (field, expected) in [
        ("profileId", Value::String(PROFILE.into())),
        ("conditionId", Value::String(id.into())),
        ("groupId", spec["groupId"].clone()),
    ] {
        if b[field] != expected {
            issues.push(format!("/binding/{field}"));
        }
    }
    let branch = match group {
        "airside" => 0,
        "economizer" => 1,
        _ => 2,
    };
    check_schema(
        b,
        &schema["oneOf"][branch],
        &schema,
        "/binding",
        &mut issues,
    );
    schedule(b, &mut issues);
    let tz = b["reportingTimezone"].as_str().and_then(clock::timezone);
    if tz.is_none() {
        issues.push("/binding/reportingTimezone".into());
    }
    let mut cohorts = vec![("/binding/proof/cohort".to_owned(), &b["proof"]["cohort"])];
    for field in ["cohorts", "optionalTargets"] {
        if let Some(o) = b[field].as_object() {
            for (k, v) in o {
                if v["kind"] != "absent" {
                    cohorts.push((format!("/binding/{field}/{}", escape(k)), v));
                }
            }
        }
    }
    let mut ids = BTreeSet::new();
    let mut units = BTreeMap::new();
    let mut columns = BTreeSet::new();
    for (path, c) in cohorts {
        if let Some(id) = c["cohortId"].as_str() {
            if !ids.insert(id) {
                issues.push(format!("{path}/cohortId"));
            }
        }
        let mut members = BTreeSet::new();
        let mut localcols = BTreeSet::new();
        if let Some(a) = c["members"].as_array() {
            for (i, m) in a.iter().enumerate() {
                if let Some(id) = m["memberId"].as_str() {
                    if !members.insert(id) {
                        issues.push(format!("{path}/members/{i}/memberId"));
                    }
                }
                if let Some(col) = m["column"].as_str() {
                    columns.insert(col.to_owned());
                    if b["identityColumn"] == col || !localcols.insert(col) {
                        issues.push(format!("{path}/members/{i}/column"));
                    }
                    if let Some(prev) = units.insert(col, c["unit"].clone()) {
                        if prev != c["unit"] {
                            issues.push(format!("{path}/unit"));
                        }
                    }
                }
            }
        }
    }
    if !issues.is_empty() {
        issues.sort();
        let path = issues.remove(0);
        let code = match path.as_str() {
            "/binding/profileId" if b.get("profileId").is_some() && b["profileId"] != PROFILE => {
                "unsupported_profile"
            }
            "/binding/conditionId" if b["conditionId"] != id => "condition_group_mismatch",
            "/binding/groupId" if b["groupId"] != spec["groupId"] => "condition_group_mismatch",
            "/binding/reportingTimezone"
                if b["reportingTimezone"]
                    .as_str()
                    .is_some_and(|zone| !zone.is_empty())
                    && tz.is_none() =>
            {
                "unsupported_clock"
            }
            "/binding/proof/kind"
                if b["proof"]["kind"].as_str().is_some_and(|kind| {
                    kind != "status-any" && (kind != "mean-speed" || group == "hot-water")
                }) =>
            {
                "unsupported_topology"
            }
            "/binding/economizerMethod"
                if b["economizerMethod"].as_str().is_some_and(|method| {
                    method != "differential-dry-bulb" && method != "fixed-high-limit"
                }) =>
            {
                "unsupported_topology"
            }
            _ => "invalid_configuration",
        };
        return Err(fail(code, path));
    }
    let (parameters, evidence) = parameters(&spec, b, params, group)?;
    Ok(Configuration {
        group: group.into(),
        spec,
        columns,
        timezone: tz,
        parameters,
        evidence,
    })
}
pub fn admit(id: &str, frame: &Value, b: &Value, params: Option<&Value>) -> Result<Run> {
    let Configuration {
        spec,
        group,
        mut columns,
        timezone: tz,
        parameters,
        evidence,
    } = configure(id, b, params)?;
    if !frame.is_object() {
        return Err(fail("invalid_shape", "/input"));
    }
    if frame.as_object().unwrap().len() != 2
        || frame
            .as_object()
            .unwrap()
            .keys()
            .any(|k| k != "columns" && k != "rows")
    {
        return Err(fail("invalid_shape", "/input"));
    }
    let Some(cols) = frame["columns"].as_array() else {
        return Err(fail("invalid_shape", "/input/columns"));
    };
    let mut names = BTreeSet::new();
    for v in cols {
        if !v
            .as_str()
            .is_some_and(|s| !s.is_empty() && names.insert(s.to_owned()))
        {
            return Err(fail("invalid_shape", "/input/columns"));
        }
    }
    columns.insert(b["identityColumn"].as_str().unwrap().to_owned());
    if let Some(column) = columns
        .difference(&names)
        .map(|column| escape(column))
        .min()
    {
        return Err(fail("missing_column", format!("/input/columns/{column}")));
    }
    let Some(rows) = frame["rows"].as_array() else {
        return Err(fail("invalid_shape", "/input/rows"));
    };
    for (i, row) in rows.iter().enumerate() {
        let path = format!("/input/rows/{i}");
        if !row.is_object()
            || row
                .as_object()
                .unwrap()
                .keys()
                .any(|k| !["values", "timestampUtc", "epochMicroseconds"].contains(&k.as_str()))
            || !row["values"].is_object()
            || row["values"]
                .as_object()
                .unwrap()
                .keys()
                .cloned()
                .collect::<BTreeSet<_>>()
                != names
        {
            return Err(fail("invalid_shape", path));
        }
        for v in row["values"].as_object().unwrap().values() {
            if v.is_array() || v.is_object() {
                return Err(fail("invalid_shape", format!("{path}/values")));
            }
        }
    }
    let identity = b["identityColumn"].as_str().unwrap();
    let mut labels = BTreeSet::new();
    for (i, row) in rows.iter().enumerate() {
        let s = row["values"][identity].as_str().ok_or_else(|| {
            fail(
                "invalid_shape",
                format!("/input/rows/{i}/values/{}", escape(identity)),
            )
        })?;
        labels.insert(s);
    }
    if labels.len() > 1 {
        let first = rows[0]["values"][identity].as_str().unwrap();
        let i = rows
            .iter()
            .position(|r| r["values"][identity] != first)
            .unwrap();
        return Err(fail(
            "mixed_equipment",
            format!("/input/rows/{i}/values/{}", escape(identity)),
        ));
    }
    if labels.iter().next().is_some_and(|s| b["equipmentId"] != *s) {
        return Err(fail(
            "equipment_identity_mismatch",
            format!("/input/rows/0/values/{}", escape(identity)),
        ));
    }
    let mut clocks = vec![];
    let mut prev = None;
    for (i, row) in rows.iter().enumerate() {
        let p = format!("/input/rows/{i}/timestamp");
        if row.get("timestampUtc").is_some() == row.get("epochMicroseconds").is_some() {
            return Err(fail("invalid_timestamp", p));
        }
        let tick = clock::parse(row, &p)?;
        if prev.is_some_and(|v| tick <= v) {
            return Err(fail("invalid_timestamp", p));
        }
        prev = Some(tick);
        clocks.push(clock::local(
            tick,
            tz.as_ref().unwrap(),
            spec["resultKind"] == "local-date",
            &p,
        )?);
    }
    Ok(Run {
        id: id.into(),
        group,
        spec,
        binding: b.clone(),
        rows: rows.clone(),
        clocks,
        parameters,
        evidence,
    })
}
fn parameters(
    spec: &Value,
    b: &Value,
    p: Option<&Value>,
    group: &str,
) -> Result<(BTreeMap<String, f64>, Value)> {
    let defaults: Value = serde_json::from_str(include_str!("../data/defaults.json")).unwrap();
    let mut names: BTreeSet<String> = spec["parameterNames"]
        .as_array()
        .unwrap()
        .iter()
        .map(|x| x.as_str().unwrap().into())
        .collect();
    if b["proof"]["kind"] == "mean-speed" {
        names.insert("operationSpeedThreshold".into());
    }
    let id = b["conditionId"].as_str().unwrap();
    if [
        "aircx.econ.insufficient-economizing",
        "aircx.econ.unnecessary-economizing",
        "aircx.econ.excess-outdoor-intake",
    ]
    .contains(&id)
        && b["economizerMethod"] == "fixed-high-limit"
    {
        names.insert("fixedHighLimitTemperature".into());
    }
    let target = associated(id);
    if spec["resultKind"] == "window"
        && target.is_some_and(|t| {
            b["optionalTargets"][t]["kind"] != "absent" && b["optionalTargets"].get(t).is_some()
        })
    {
        names.insert("trackingAllowance".into());
    }
    let empty = json!({});
    let p = p.unwrap_or(&empty);
    if !p.is_object() {
        return Err(fail("invalid_configuration", "/parameters"));
    }
    let mut issues = vec![];
    let mut values = BTreeMap::new();
    let mut evidence = json!({});
    for k in p.as_object().unwrap().keys() {
        if !names.contains(k) {
            issues.push((
                format!("/parameters/{}", escape(k)),
                "invalid_configuration",
            ));
        }
    }
    for k in names {
        let d = &defaults[&k];
        let nominal = spec["defaultOverridesByGroup"][&k]
            .as_f64()
            .unwrap_or_else(|| d["sourceDefault"].as_f64().unwrap());
        let canonical = p
            .get(&k)
            .and_then(Value::as_f64)
            .unwrap_or_else(|| numeric::inverse(nominal, d["sourceUnit"].as_str().unwrap()));
        let path = format!("/parameters/{}", escape(&k));
        let bounds = &d["schemaBounds"];
        if p.get(&k).is_some_and(|v| v.as_f64().is_none())
            || !canonical.is_finite()
            || bounds["minimum"].as_f64().is_some_and(|x| canonical < x)
            || bounds["maximum"].as_f64().is_some_and(|x| canonical > x)
            || bounds["exclusiveMinimum"]
                .as_f64()
                .is_some_and(|x| canonical <= x)
            || (bounds["type"] == "integer" && canonical.fract() != 0.0)
        {
            issues.push((path.clone(), "invalid_configuration"));
            continue;
        }
        let Some(wire) = numeric::convert(canonical, d["canonicalUnit"].as_str().unwrap(), group)
        else {
            issues.push((path, "unrepresentable_static_value"));
            continue;
        };
        values.insert(k.clone(), wire);
        evidence[&k] = json!({"canonicalValue":canonical,"canonicalUnit":d["canonicalUnit"],"nominalSourceValue":nominal,"sourceUnit":d["sourceUnit"],"effectiveWireValue":wire,"wireHex":numeric::hex(wire),"explicitOverride":p.get(&k).is_some()});
    }
    for (lo, hi) in [
        ("minimumLoopPressure", "maximumLoopPressure"),
        (
            "minimumSupplyWaterTemperature",
            "maximumSupplyWaterTemperature",
        ),
        (
            "minimumReturnWaterTemperature",
            "maximumReturnWaterTemperature",
        ),
        ("minimumOutdoorTemperature", "maximumOutdoorTemperature"),
        ("minimumReturnTemperature", "maximumReturnTemperature"),
        ("minimumMixedTemperature", "maximumMixedTemperature"),
        ("mixingWindowSeconds", "mixingMaximumSpanSeconds"),
        ("analysisWindowSeconds", "maximumSpanSeconds"),
    ] {
        if let (Some(a), Some(z)) = (values.get(lo), values.get(hi)) {
            if a >= z {
                issues.push((format!("/parameters/{hi}"), "invalid_configuration"));
            }
        }
    }
    if !issues.is_empty() {
        issues.sort();
        let (p, c) = issues.remove(0);
        return Err(fail(c, p));
    }
    Ok((values, evidence))
}
pub fn associated(id: &str) -> Option<&'static str> {
    if id.starts_with("aircx.air.") {
        if id.contains("pressure") {
            Some("ductPressureTarget")
        } else if id.contains("sat") {
            Some("supplyTemperatureTarget")
        } else {
            None
        }
    } else if id.starts_with("aircx.hw.") {
        if id.contains("pressure") {
            Some("loopPressureTarget")
        } else {
            Some("supplyWaterTemperatureTarget")
        }
    } else {
        None
    }
}
