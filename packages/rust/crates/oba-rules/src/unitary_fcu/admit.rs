use super::json::{parse_tokens, ptr, schema};
use serde_json::{json, Value};
use std::collections::BTreeMap;
pub const T: &str = "oba-unitary-fcu-json-v1";
pub const P: &str = "oba-g36-fcu-sz-60s-v1";
pub fn err(id: Option<&str>, code: &str, path: &str, message: &str) -> Value {
    json!({"transportId":T,"policyId":P,"ruleId":id,"error":{"code":code,"path":path,"message":message}})
}
pub struct Request {
    pub _numeric_tokens: super::json::NumericTokens,
    pub v: Value,
    pub times: Vec<i64>,
    pub p: BTreeMap<String, f64>,
    pub w: BTreeMap<String, f64>,
    pub available: bool,
}
fn fail(id: &str, path: &str, msg: &str) -> Value {
    err(Some(id), "invalid_configuration", path, msg)
}
pub fn admit(id: &str, k: usize, raw: &str) -> Result<Request, Value> {
    let (v, numeric_tokens) = parse_tokens(raw).map_err(|_| {
        err(
            Some(id),
            "request_shape",
            "",
            "Request must be strict JSON.",
        )
    })?;
    let o = v
        .as_object()
        .filter(|_| !numeric_tokens.iter().any(|(p, _, _)| p.is_empty()))
        .ok_or_else(|| err(Some(id), "request_shape", "", "Request must be an object."))?;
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
    for f in fields {
        if !o.contains_key(f) {
            return Err(err(
                Some(id),
                "request_shape",
                &format!("/{f}"),
                "Request field is missing or unknown.",
            ));
        }
    }
    let mut unknown: Vec<_> = o.keys().filter(|x| !fields.contains(&x.as_str())).collect();
    unknown.sort();
    if let Some(f) = unknown.first() {
        return Err(err(
            Some(id),
            "request_shape",
            &format!("/{}", ptr(f)),
            "Request field is missing or unknown.",
        ));
    }
    for (f, val, msg) in [
        ("transportId", T, "Unsupported native transport."),
        ("policyId", P, "Unsupported unitary policy."),
    ] {
        if v[f] != val {
            return Err(fail(id, &format!("/{f}"), msg));
        }
    }
    if v["equipmentId"].as_str().is_none_or(|s| s.is_empty())
        || v["equipmentId"] != v["unitaryBinding"]["hardwareId"]
    {
        return Err(fail(
            id,
            "/equipmentId",
            "Equipment identity is inconsistent.",
        ));
    }
    let b = &v["unitaryBinding"];
    let bs: Value = serde_json::from_str(include_str!("binding.json")).unwrap();
    let bf = |s: &str| {
        fail(
            id,
            &format!("/unitaryBinding{s}"),
            "FCU binding is invalid.",
        )
    };
    schema(b, &bs, "", &numeric_tokens).map_err(|s| bf(&s))?;
    for coil in ["heating", "cooling"] {
        if b[format!("{coil}Installed")] != b["coils"][coil]["installed"] {
            return Err(bf(&format!("/{coil}Installed")));
        }
    }
    if b["family"] != "fcu" {
        return Err(bf("/family"));
    }
    if k >= 4 && !b["returnSensorInstalled"].is_boolean() {
        return Err(bf("/returnSensorInstalled"));
    }
    let available = match k {
        2 => b["heatingInstalled"] == true,
        3 => b["coolingInstalled"] == true,
        4 => b["coolingInstalled"] == true && b["returnSensorInstalled"] == true,
        5 => b["heatingInstalled"] == true && b["returnSensorInstalled"] == true,
        _ => true,
    };
    if k >= 4 && available && b.get("temperatureGeometry").is_none() {
        return Err(bf("/temperatureGeometry"));
    }
    if let Some(g) = b.get("temperatureGeometry") {
        if k >= 4 && g["coilPath"] != if k == 4 { "cooling" } else { "heating" } {
            return Err(bf("/temperatureGeometry/coilPath"));
        }
        if g["returnSensor"] == g["supplySensor"] {
            return Err(bf("/temperatureGeometry/supplySensor"));
        }
        if g["includedFanRiseK"].as_f64()
            != if g["pairIncludesFan"] == true {
                g["nominalPhysicalFanRiseK"].as_f64()
            } else {
                Some(0.)
            }
        {
            return Err(bf("/temperatureGeometry/includedFanRiseK"));
        }
    }
    let mut channels = vec![
        b["proof"]["column"].as_str().unwrap(),
        b["operatorSuppression"]["column"].as_str().unwrap(),
        b["servedGroups"]["latestModeChangedColumn"]
            .as_str()
            .unwrap(),
    ];
    for coil in ["heating", "cooling"] {
        if let Some(c) = b["coils"][coil]["commandColumn"].as_str() {
            channels.push(c)
        }
    }
    if k > 1 {
        channels.push("S");
        if k < 4 {
            channels.push("SP")
        } else {
            channels.push("R")
        }
    }
    let mut seen = std::collections::BTreeSet::new();
    for c in &channels {
        if !seen.insert(*c) {
            return Err(bf(""));
        }
    }
    let mut p = BTreeMap::new();
    for (n, d) in [
        ("alarmDelaySeconds", 1800.),
        ("modeDelaySeconds", 1800.),
        ("coverageFloor", 0.),
        ("startupSeconds", 0.),
        ("testModeDurationSeconds", 7200.),
        ("testModeStartedAt", -1.),
    ] {
        p.insert(n.to_string(), d);
    }
    if k == 1 {
        p.insert("maxTransitions".into(), 7.);
        p.insert("transitionWindowSeconds".into(), 3600.);
    } else {
        p.insert("eS".into(), 1.);
        if k >= 4 {
            p.insert("eR".into(), 1.);
            p.insert("includedFanRise".into(), 0.5);
        }
    }
    let pf = |s: &str| fail(id, &format!("/parameters{s}"), "FCU parameter is invalid.");
    let po = v["parameters"]
        .as_object()
        .filter(|_| !numeric_tokens.iter().any(|(p, _, _)| p == "/parameters"))
        .ok_or_else(|| pf(""))?;
    let mut keys: Vec<_> = po.keys().collect();
    keys.sort();
    for n in keys {
        let x = po[n].as_f64().ok_or_else(|| pf(&format!("/{}", ptr(n))))?;
        let (min, max) = match n.as_str() {
            "testModeStartedAt" => (-f64::MAX, f64::MAX),
            "testModeDurationSeconds" => (1., 7200.),
            "startupSeconds" => (0., 0.),
            "transitionWindowSeconds" => (3600., 3600.),
            "eS" | "eR" => (0., 20.),
            "coverageFloor" => (0., 1.),
            _ => (0., f64::MAX),
        };
        if !p.contains_key(n) || x < min || x > max {
            return Err(pf(&format!("/{}", ptr(n))));
        }
        p.insert(n.clone(), x);
    }
    if k >= 4 {
        if let Some(g) = b.get("temperatureGeometry") {
            if p["includedFanRise"] != g["includedFanRiseK"].as_f64().unwrap() {
                return Err(pf("/includedFanRise"));
            }
        }
    }
    let mut w = BTreeMap::new();
    if k > 1 {
        w.insert("S".into(), 300.);
        if k >= 4 {
            w.insert("R".into(), 300.);
        }
    }
    let wf = |s: &str| {
        fail(
            id,
            &format!("/measurementWindowsSeconds{s}"),
            "Measurement window is invalid.",
        )
    };
    let wo = v["measurementWindowsSeconds"]
        .as_object()
        .filter(|_| {
            !numeric_tokens
                .iter()
                .any(|(p, _, _)| p == "/measurementWindowsSeconds")
        })
        .ok_or_else(|| wf(""))?;
    let mut keys: Vec<_> = wo.keys().collect();
    keys.sort();
    for n in keys {
        let x = wo[n].as_f64().ok_or_else(|| wf(&format!("/{}", ptr(n))))?;
        if !w.contains_key(n) || x < 0. {
            return Err(wf(&format!("/{}", ptr(n))));
        }
        w.insert(n.clone(), x);
    }
    let ts = v["timestampsUtc"].as_array().ok_or_else(|| {
        err(
            Some(id),
            "request_shape",
            "/timestampsUtc",
            "Timestamp must follow the supplied UTC 60-second grid.",
        )
    })?;
    let cf = |s: &str| {
        err(
            Some(id),
            "request_shape",
            &format!("/columns{s}"),
            "Column array or scalar shape is invalid.",
        )
    };
    let co = v["columns"]
        .as_object()
        .filter(|_| !numeric_tokens.iter().any(|(p, _, _)| p == "/columns"))
        .ok_or_else(|| cf(""))?;
    let mut keys: Vec<_> = co.keys().collect();
    keys.sort();
    for n in keys {
        let a = co[n]
            .as_array()
            .filter(|a| a.len() == ts.len())
            .ok_or_else(|| cf(&format!("/{}", ptr(n))))?;
        for (i, x) in a.iter().enumerate() {
            if (x.is_array() || x.is_object())
                && !numeric_tokens
                    .iter()
                    .any(|(p, _, _)| p == &format!("/columns/{}/{i}", ptr(n)))
            {
                return Err(cf(&format!("/{}/{i}", ptr(n))));
            }
        }
    }
    let mut times = vec![];
    for (i, x) in ts.iter().enumerate() {
        let t = x.as_str().and_then(clock);
        if t.is_none()
            || times
                .last()
                .is_some_and(|prev| t.unwrap() <= *prev || (t.unwrap() - prev) % 60_000_000 != 0)
        {
            return Err(err(
                Some(id),
                "invalid_timestamp",
                &format!("/timestampsUtc/{i}"),
                "Timestamp must follow the supplied UTC 60-second grid.",
            ));
        }
        times.push(t.unwrap());
    }
    if let Some(a) = co.get("equipment_id") {
        for (i, x) in a.as_array().unwrap().iter().enumerate() {
            if !x.is_string() || x != &v["equipmentId"] {
                return Err(fail(
                    id,
                    &format!("/columns/equipment_id/{i}"),
                    "Equipment history identity is inconsistent.",
                ));
            }
        }
    }
    let mut required = channels[..3].to_vec();
    for coil in ["heating", "cooling"] {
        if let Some(c) = b["coils"][coil]["commandColumn"].as_str() {
            required.push(c)
        }
    }
    if available && k > 1 {
        required.push("S");
        required.push(if k >= 4 { "R" } else { "SP" })
    }
    required.sort();
    if !available {
        required.clear();
    }
    for n in required {
        if !co.contains_key(n) {
            return Err(fail(
                id,
                &format!("/columns/{}", ptr(n)),
                "Required bound column is missing.",
            ));
        }
    }
    Ok(Request {
        v,
        times,
        p,
        w,
        available,
        _numeric_tokens: numeric_tokens,
    })
}
pub fn clock(s: &str) -> Option<i64> {
    let b = s.as_bytes();
    if b.len() < 20
        || b[4] != b'-'
        || b[7] != b'-'
        || b[10] != b'T'
        || b[13] != b':'
        || b[16] != b':'
        || *b.last()? != b'Z'
    {
        return None;
    }
    let num = |a: usize, z: usize| -> Option<i64> {
        let t = b.get(a..z)?;
        if !t.iter().all(u8::is_ascii_digit) {
            return None;
        }
        std::str::from_utf8(t).ok()?.parse().ok()
    };
    let y = num(0, 4)?;
    let m = num(5, 7)?;
    let d = num(8, 10)?;
    let h = num(11, 13)?;
    let mi = num(14, 16)?;
    let sec = num(17, 19)?;
    if y == 0 || !(1..=12).contains(&m) || h > 23 || mi > 59 || sec > 59 {
        return None;
    }
    let leap = y % 4 == 0 && (y % 100 != 0 || y % 400 == 0);
    let days = [
        31,
        if leap { 29 } else { 28 },
        31,
        30,
        31,
        30,
        31,
        31,
        30,
        31,
        30,
        31,
    ];
    if d < 1 || d > days[(m - 1) as usize] {
        return None;
    }
    let us = if b.len() == 20 {
        0
    } else {
        if b[19] != b'.' || b.len() < 22 || b.len() > 27 {
            return None;
        }
        let n = b.len() - 21;
        num(20, b.len() - 1)? * 10i64.pow((6 - n) as u32)
    };
    let prev = y - 1;
    let mut total = 365 * prev + prev / 4 - prev / 100 + prev / 400;
    for x in &days[..(m - 1) as usize] {
        total += x
    }
    total += d - 1;
    Some(((total - 719162) * 86400 + h * 3600 + mi * 60 + sec) * 1_000_000 + us)
}
