//! Selected identity preflight and ordered raw transport admission.
use super::{
    clock,
    columns::{Columns, Handle},
    schema, strict,
};
use serde_json::{json, Value};
use std::{
    collections::{BTreeMap, BTreeSet},
    sync::OnceLock,
};
pub const TRANSPORT: &str = "oba-unitary-szvav-json-v1";
pub const POLICY: &str = "oba-g36-fcu-sz-60s-v1";
pub fn definitions() -> &'static Value {
    static DEFINITIONS: OnceLock<Value> = OnceLock::new();
    DEFINITIONS.get_or_init(|| {
        serde_json::from_str(include_str!("source/szvav-definitions.json")).unwrap()
    })
}
pub fn definition(id: &str) -> Option<&'static Value> {
    definitions()["rules"]
        .as_array()
        .unwrap()
        .iter()
        .find(|r| r["cardId"] == id)
}
pub fn error(id: Option<&str>, kind: &str, path: &str) -> Value {
    static ERRORS: OnceLock<Value> = OnceLock::new();
    let errors = ERRORS
        .get_or_init(|| serde_json::from_str(include_str!("source/error-policy.json")).unwrap());
    let entry = errors["orderedErrors"]
        .as_array()
        .unwrap()
        .iter()
        .find(|v| v["id"] == kind)
        .unwrap();
    json!({"transportId":TRANSPORT,"policyId":POLICY,"ruleId":id,"error":{"code":entry["code"],"message":entry["message"],"path":path}})
}
pub struct Request {
    pub document: Value,
    columns: Columns,
    pub times: Vec<i64>,
    pub parameters: BTreeMap<String, f64>,
    pub windows: BTreeMap<String, f64>,
    pub roles: BTreeMap<String, String>,
    pub structural: bool,
}
impl Request {
    pub fn binding(&self) -> &Value {
        &self.document["unitaryBinding"]
    }
    pub(super) fn role_handle(&self, role: &str) -> Handle {
        self.columns.handle(role)
    }
    pub(super) fn cell_at(&self, handle: Handle, row: usize) -> &Value {
        self.columns.cell_at(handle, row)
    }
    pub(super) fn number_at(&self, handle: Handle, row: usize) -> Option<f64> {
        schema::number(self.cell_at(handle, row))
    }
    // Preserve generic helper behavior for private reference/control callers.
    #[allow(dead_code)]
    pub fn role_cell(&self, role: &str, row: usize) -> &Value {
        self.columns.cell(role, row)
    }
    #[allow(dead_code)]
    pub fn role_number(&self, role: &str, row: usize) -> Option<f64> {
        schema::number(self.role_cell(role, row))
    }
}
pub fn admit(id: &str, raw: &str) -> Result<Request, Value> {
    let Some(def) = definition(id) else {
        return Err(error(None, "preflight.unknown", "/ruleId"));
    };
    let fail = |kind, path: &str| error(Some(id), kind, path);
    let mut document = strict::parse(raw).map_err(|_| fail("json", ""))?;
    let root = document.as_object().ok_or_else(|| fail("root", ""))?;
    let fields = [
        "transportId",
        "policyId",
        "equipmentId",
        "unitaryBinding",
        "timestampsUtc",
        "columns",
        "parameters",
        "measurementWindowsSeconds",
    ];
    for field in fields {
        if !root.contains_key(field) {
            return Err(fail("root.fields", &format!("/{field}")));
        }
    }
    for field in root.keys() {
        if !fields.contains(&field.as_str()) {
            return Err(fail("root.fields", &format!("/{}", schema::pointer(field))));
        }
    }
    if document["transportId"] != TRANSPORT {
        return Err(fail("transport", "/transportId"));
    }
    if document["policyId"] != POLICY {
        return Err(fail("policy", "/policyId"));
    }
    let equipment = document["equipmentId"]
        .as_str()
        .filter(|s| !s.is_empty())
        .ok_or_else(|| fail("equipment", "/equipmentId"))?;
    let binding = &document["unitaryBinding"];
    schema::validate(
        binding,
        include_str!("source/unitary-binding.schema.json"),
        "/unitaryBinding",
    )
    .map_err(|path| fail("binding", &path))?;
    for (kind, flag) in [
        ("heating", "heatingInstalled"),
        ("cooling", "coolingInstalled"),
    ] {
        if binding[flag] != binding["coils"][kind]["installed"] {
            return Err(fail(
                "binding",
                &format!("/unitaryBinding/coils/{kind}/installed"),
            ));
        }
    }
    if binding["family"] != "szvav" {
        return Err(fail("binding", "/unitaryBinding/family"));
    }
    if binding["hardwareId"] != equipment {
        return Err(fail("binding", "/unitaryBinding/hardwareId"));
    }
    let condition = def["pipeline"]["unitary"]["condition"].as_u64().unwrap();
    if ([2, 3, 5, 6, 8, 10, 12].contains(&condition) || binding["method"] == "thermalRatio")
        && !binding["MATInstalled"].is_boolean()
    {
        return Err(fail("binding", "/unitaryBinding/MATInstalled"));
    }
    if condition == 6 {
        if !["thermalRatio", "airflowStation"]
            .iter()
            .any(|method| binding["method"] == *method)
        {
            return Err(fail("binding", "/unitaryBinding/method"));
        }
        if binding["method"] == "thermalRatio" && binding["MATInstalled"] != true {
            return Err(fail("binding", "/unitaryBinding/MATInstalled"));
        }
    }
    let mut roles: BTreeMap<String, String> = BTreeMap::new();
    for (role, path) in [
        ("proof", "/proof/column"),
        ("suppression", "/operatorSuppression/column"),
        ("mode", "/servedGroups/latestModeChangedColumn"),
        ("damper", "/outdoorTopology/damperColumn"),
        ("endpoint", "/outdoorTopology/minimumEndpoint/column"),
    ] {
        roles.insert(
            role.into(),
            binding
                .pointer(path)
                .and_then(Value::as_str)
                .unwrap()
                .to_owned(),
        );
    }
    for (role, kind) in [("H", "heating"), ("C", "cooling")] {
        if binding["coils"][kind]["installed"] == true {
            roles.insert(
                role.into(),
                binding["coils"][kind]["commandColumn"]
                    .as_str()
                    .unwrap()
                    .into(),
            );
        }
    }
    let structural = def["structuralRequirements"]
        .as_array()
        .unwrap()
        .iter()
        .all(|v| binding[v.as_str().unwrap()] == true);
    let operands = def["operands"].as_object().unwrap();
    for operand in operands.values() {
        if let Some(symbol) = operand["columnSymbol"].as_str() {
            if !["H", "C", "CE", "CL", "HE", "HL"].contains(&symbol) {
                roles.insert(symbol.into(), symbol.into());
            }
        }
    }
    if condition == 14 || condition == 15 {
        let station = &binding["referenceStations"];
        if !station.is_object() {
            return Err(fail("binding", "/unitaryBinding/referenceStations"));
        }
        if station["path"]
            != if condition == 14 {
                "own cooling coil"
            } else {
                "own heating coil"
            }
        {
            return Err(fail("binding", "/unitaryBinding/referenceStations/path"));
        }
        if station["enteringColumn"] == station["leavingColumn"] {
            return Err(fail(
                "binding",
                "/unitaryBinding/referenceStations/leavingColumn",
            ));
        }
        let names = if condition == 14 {
            ["CE", "CL"]
        } else {
            ["HE", "HL"]
        };
        for (role, key) in names.into_iter().zip(["enteringColumn", "leavingColumn"]) {
            roles.insert(role.into(), station[key].as_str().unwrap().into());
        }
    }
    let selected_o = operands.values().any(|v| v["columnSymbol"] == "O");
    if selected_o && !binding["outdoorTemperatureReference"].is_object() {
        return Err(fail(
            "binding",
            "/unitaryBinding/outdoorTemperatureReference",
        ));
    }
    if condition == 6 {
        for (role, path) in [
            ("total", "/totalFlow/column"),
            ("speed", "/totalFlow/fanSpeedColumn"),
            ("maxSpeed", "/totalFlow/MaxCoolSpeed/column"),
            ("minimumDemand", "/activeMinimumDemand/column"),
            ("outdoorFlow", "/outdoorFlowStation/column"),
        ] {
            if role == "outdoorFlow" && binding["method"] != "airflowStation" {
                continue;
            }
            if let Some(column) = binding.pointer(path).and_then(Value::as_str) {
                roles.insert(role.into(), column.into());
            }
        }
    }
    let mut seen = BTreeSet::new();
    for column in roles.values() {
        if !seen.insert(column) {
            return Err(fail("binding", "/unitaryBinding"));
        }
    }
    let parameters_object = document["parameters"]
        .as_object()
        .ok_or_else(|| fail("parameters", "/parameters"))?;
    let metadata = def["parameters"].as_array().unwrap();
    let mut parameters = BTreeMap::new();
    let mut parameter_names: BTreeSet<&str> = metadata
        .iter()
        .filter_map(|v| v["name"].as_str())
        .filter(|name| *name != "allMeasurementWindowSeconds")
        .collect();
    parameter_names.extend(parameters_object.keys().map(String::as_str));
    for name in parameter_names {
        let path = format!("/parameters/{}", schema::pointer(name));
        let Some(meta) = metadata
            .iter()
            .find(|v| v["name"] == name && name != "allMeasurementWindowSeconds")
        else {
            return Err(fail("parameters", &path));
        };
        let value = parameters_object.get(name).unwrap_or(&meta["default"]);
        let n = schema::number(value).ok_or_else(|| fail("parameters", &path))?;
        if n < meta["min"].as_f64().unwrap() || n > meta["max"].as_f64().unwrap() {
            return Err(fail("parameters", &path));
        }
        parameters.insert(name.to_string(), n);
    }
    if let Some(allowance) = parameters.get("eO") {
        if (*allowance != 1. && !parameters_object.contains_key("eO"))
            || Some(*allowance)
                != schema::number(&binding["outdoorTemperatureReference"]["nominalAllowanceK"])
        {
            return Err(fail("parameters", "/parameters/eO"));
        }
    }
    if let Some(rise) = parameters.get("includedFanRise") {
        if Some(*rise) != schema::number(&binding["referenceStations"]["includedFanRiseK"]) {
            return Err(fail("parameters", "/parameters/includedFanRise"));
        }
    }
    let windows_object = document["measurementWindowsSeconds"]
        .as_object()
        .ok_or_else(|| fail("windows", "/measurementWindowsSeconds"))?;
    let mut windows = BTreeMap::new();
    for operand in operands.values() {
        if operand["stage"] == "held-mean" {
            windows.insert(operand["columnSymbol"].as_str().unwrap().to_string(), 300.);
        }
    }
    for (name, value) in windows_object {
        let path = format!("/measurementWindowsSeconds/{}", schema::pointer(name));
        if !windows.contains_key(name) {
            return Err(fail("windows", &path));
        }
        let n = schema::number(value)
            .filter(|n| *n >= 0.)
            .ok_or_else(|| fail("windows", &path))?;
        windows.insert(name.clone(), n);
    }
    let clocks = document["timestampsUtc"]
        .as_array()
        .ok_or_else(|| fail("columns", "/timestampsUtc"))?;
    let columns = document["columns"]
        .as_object()
        .ok_or_else(|| fail("columns", "/columns"))?;
    for (column, value) in columns {
        let path = format!("/columns/{}", schema::pointer(column));
        let array = value
            .as_array()
            .filter(|a| a.len() == clocks.len())
            .ok_or_else(|| fail("columns", &path))?;
        for (i, cell) in array.iter().enumerate() {
            if cell.is_object() || cell.is_array() {
                return Err(fail("columns", &format!("{path}/{i}")));
            }
        }
    }
    let mut times = Vec::new();
    for (i, value) in clocks.iter().enumerate() {
        let t = value
            .as_str()
            .and_then(clock::timestamp)
            .ok_or_else(|| fail("clock", &format!("/timestampsUtc/{i}")))?;
        if let Some(previous) = times.last() {
            let step = t - previous;
            if step <= 0 || step % 60_000_000 != 0 {
                return Err(fail("clock", &format!("/timestampsUtc/{i}")));
            }
        }
        times.push(t);
    }
    if let Some(history) = columns.get("equipment_id") {
        for (i, value) in history.as_array().unwrap().iter().enumerate() {
            if value != equipment {
                return Err(fail("equipment", &format!("/columns/equipment_id/{i}")));
            }
        }
    }
    if structural {
        let mut required = BTreeSet::new();
        for (role, column) in &roles {
            if !(condition == 6 && role == "M" && binding["MATInstalled"] == false) {
                required.insert(column);
            }
        }
        for column in required {
            if !columns.contains_key(column) {
                return Err(fail(
                    "required.column",
                    &format!("/columns/{}", schema::pointer(column)),
                ));
            }
        }
    }
    // Resolve only after every original admission check has completed. Move arrays;
    // do not clone histories or alter the values retained in each cell.
    let columns = Columns::new(document["columns"].take(), &roles);
    Ok(Request {
        document,
        columns,
        times,
        parameters,
        windows,
        roles,
        structural,
    })
}
