use super::*;
use std::{fs, path::PathBuf};
fn root() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("_generated/test-fixtures")
}
fn fixtures() -> PathBuf {
    root().join("docs/evidence/chw1-private-native-20261216/_generated")
}
fn read(path: PathBuf) -> Value {
    serde_json::from_slice(&fs::read(path).unwrap()).unwrap()
}
fn admission() -> Admission<'static> {
    Admission {
        profile: PROFILE,
        rule: RULE,
        enabled: true,
    }
}
fn healthy() -> Value {
    read(fixtures().join("source-observations/healthy/frozen-input-and-expectation.json"))
        ["request"]
        .clone()
}
fn bytes(value: &Value) -> Vec<u8> {
    serde_json::to_vec(value).unwrap()
}
fn error(raw: &[u8], code: &str, path: Option<&str>) {
    let error = run(RULE, raw, Some(&admission()), None).unwrap_err();
    assert_eq!(error.code, code, "{error:?}");
    if let Some(path) = path {
        assert_eq!(error.path, path);
    }
    assert!(!error.message.is_empty());
}
fn keyed(mut rows: Vec<Value>) -> Vec<Value> {
    rows.sort_by_key(|r| r["equipment_id"].as_str().map(str::to_owned));
    rows
}
#[test]
fn all67_original_complete_source_wires() {
    let index = read(fixtures().join("source-fixtures-index.json"));
    let cases = index["records"].as_array().unwrap();
    assert_eq!(cases.len(), 67);
    for case in cases {
        let id = case["id"].as_str().unwrap();
        let folder = fixtures().join("source-observations").join(id);
        let frozen = read(folder.join("frozen-input-and-expectation.json"));
        let expected = read(folder.join("actual-original-source.json"));
        let request = bytes(&frozen["request"]);
        let actual = run(
            RULE,
            &request,
            Some(&admission()),
            frozen["omitHistoryColumn"].as_str(),
        );
        if let Some(destination) = std::env::var_os("OBA_CHW_PRIVATE_ACTUAL") {
            let path = PathBuf::from(destination);
            fs::create_dir_all(&path).unwrap();
            let record = match &actual {
                Ok(out) => {
                    json!({"envelope":out.envelope,"raw_request_equal":out.raw_request==request})
                }
                Err(e) => {
                    json!({"code":e.code,"path":e.path,"sqlstate":e.sqlstate,"message":e.message})
                }
            };
            fs::write(
                path.join(format!("{id}.json")),
                serde_json::to_vec_pretty(&record).unwrap(),
            )
            .unwrap();
        }
        if let Some(state) = expected["error"]["sqlState"].as_str() {
            let error = actual.unwrap_err();
            assert_eq!(error.code, "source_execution_error", "{id}");
            assert_eq!(error.sqlstate, Some(state), "{id}");
        } else {
            let out = actual.unwrap_or_else(|e| panic!("{id}: {e:?}"));
            assert_eq!(out.raw_request, request);
            assert_eq!(
                keyed(out.envelope["aggregates"].as_array().unwrap().clone()),
                keyed(expected["rows"].as_array().unwrap().clone()),
                "{id}"
            );
            assert_eq!(
                expected["types"]
                    .as_array()
                    .unwrap()
                    .iter()
                    .map(|r| r["typeOid"].as_u64().unwrap())
                    .collect::<Vec<_>>(),
                vec![25, 1700, 1700, 1700, 1700]
            );
        }
    }
}
#[test]
fn unavailable_and_selector_before_bytes() {
    let invalid = b"\xff";
    assert_eq!(
        run("bad", invalid, None, None).unwrap_err().code,
        "candidate_unavailable"
    );
    let disabled = Admission {
        enabled: false,
        ..admission()
    };
    assert_eq!(
        run("bad", invalid, Some(&disabled), None).unwrap_err().code,
        "candidate_unavailable"
    );
    assert_eq!(
        run("bad", invalid, Some(&admission()), None)
            .unwrap_err()
            .code,
        "rule_identity"
    );
}
#[test]
fn strict_json_and_number_kinds() {
    for raw in [
        b"{\"a\":0,\"a\":1}".as_slice(),
        b"{\"x\":{\"a\":0,\"\\u0061\":1}}",
        b"{\"x\":NaN}",
        b"{\"x\":Infinity}",
        b"\xff",
        b"{\"x\":\"\\ud800\"}",
    ] {
        error(raw, "strict_json", Some(""));
    }
    for poll in [
        json!(true),
        json!({}),
        json!({"$serde_json::private::Number":"300"}),
    ] {
        let mut v = healthy();
        v["pollSeconds"] = poll;
        error(&bytes(&v), "source_parameters", Some("/pollSeconds"));
    }
    for bad in [
        json!(true),
        json!("6"),
        json!({"$serde_json::private::Number":"6"}),
    ] {
        let mut v = healthy();
        v["rows"][0]["supply_chilled_water_temperature"] = bad;
        error(&bytes(&v), "numeric_cell", None);
    }
}
#[test]
fn ignored_alias_depth_and_order() {
    let mut v = healthy();
    v["sourceTunerOverrides"] = json!({});
    let serialized = String::from_utf8(bytes(&v)).unwrap();
    let prefix = serialized.replace(
        "\"sourceTunerOverrides\":{}",
        "\"sourceTunerOverrides\":{\"require_run_proof\":0,\"require_operational_gate\":TOKEN}",
    );
    assert_ne!(prefix, serialized);
    for (depth, pass) in [(94, true), (95, false)] {
        let nested = format!("{}\"[\\\"quoted]\"{}", "[".repeat(depth), "]".repeat(depth));
        let request = prefix.replace("TOKEN", &nested);
        if pass {
            assert_eq!(
                run(RULE, request.as_bytes(), Some(&admission()), None)
                    .unwrap()
                    .raw_request,
                request.as_bytes()
            );
        } else {
            error(request.as_bytes(), "strict_json", None);
        }
    }
    let request = prefix.replace("TOKEN", "1e400");
    assert!(run(RULE, request.as_bytes(), Some(&admission()), None).is_ok());
    error(
        prefix.replace("TOKEN", "NaN").as_bytes(),
        "strict_json",
        None,
    );
    for (members, key) in [
        ("\"min_dt\":null,\"confirm_min\":null", "min_dt"),
        ("\"confirm_min\":null,\"min_dt\":null", "confirm_min"),
    ] {
        let request = serialized.replace(
            "\"sourceTunerOverrides\":{}",
            &format!("\"sourceTunerOverrides\":{{{members}}}"),
        );
        error(
            request.as_bytes(),
            "source_parameters",
            Some(&format!("/sourceTunerOverrides/{key}")),
        );
    }
    v["sourceTunerOverrides"] = json!({"require_operational_gate":0,"require_run_proof":{}});
    error(
        &bytes(&v),
        "source_parameters",
        Some("/sourceTunerOverrides/require_run_proof"),
    );
}
#[test]
fn clock_identity_and_literal_preservation() {
    let mut v = healthy();
    v["rows"][1]["timestamp_utc"] = v["rows"][0]["timestamp_utc"].clone();
    error(&bytes(&v), "timestamp", Some("/rows/1/timestamp_utc"));
    let mut v = healthy();
    v["rows"][0]["equipment_id"] = json!("\0");
    error(&bytes(&v), "equipment_identity", None);
    let mut v = healthy();
    v["rows"][0]
        .as_object_mut()
        .unwrap()
        .remove("operating_status");
    error(&bytes(&v), "columns", None);
    let mut v = healthy();
    for row in v["rows"].as_array_mut().unwrap() {
        row["equipment_id"] = json!("CHW-é");
    }
    let request = format!(
        " \n{}\n",
        String::from_utf8(bytes(&v)).unwrap().replace(
            "\"pump_operating_status\":1",
            "\"pump_operating_status\":-0"
        )
    );
    assert_eq!(
        run(RULE, request.as_bytes(), Some(&admission()), None)
            .unwrap()
            .raw_request,
        request.as_bytes()
    );
}
#[test]
fn explicit_bound_facade_no_sort_or_unit_inference() {
    let mut roles = serde_json::Map::new();
    for (role, unit) in input::ROLES
        .iter()
        .zip(["DEG_C", "DEG_C", "1", "1", "1", "A", "kW", "L/s", "1"])
    {
        roles.insert(
            (*role).into(),
            json!({"sourceColumn":role,"sourceUnit":unit}),
        );
    }
    let mut binding =
        json!({"hardwareRef":"qualified-water-loop","sourceIdentity":"CHW-HAND","roles":roles});
    let parsed = json::parse(&bytes(&binding)).unwrap();
    let mut v = healthy();
    assert_eq!(
        bound::evaluate(RULE, &bytes(&v), &parsed, Some(&admission())).unwrap()["equipmentId"],
        "qualified-water-loop"
    );
    v["rows"].as_array_mut().unwrap().reverse();
    assert_eq!(
        bound::evaluate(RULE, &bytes(&v), &parsed, Some(&admission()))
            .unwrap_err()
            .code,
        "timestamp"
    );
    v["rows"] = json!([]);
    assert!(
        bound::evaluate(RULE, &bytes(&v), &parsed, Some(&admission())).unwrap()["aggregate"]
            .is_null()
    );
    binding["roles"]["chiller_electric_power"]["sourceUnit"] = json!("W");
    let parsed = json::parse(&bytes(&binding)).unwrap();
    assert_eq!(
        bound::evaluate(RULE, &bytes(&v), &parsed, Some(&admission()))
            .unwrap_err()
            .code,
        "binding"
    );
}

#[test]
fn bound_hardware_unicode25_and_identity_kind() {
    let mut roles = serde_json::Map::new();
    for (role, unit) in input::ROLES
        .iter()
        .zip(["DEG_C", "DEG_C", "1", "1", "1", "A", "kW", "L/s", "1"])
    {
        roles.insert(
            (*role).into(),
            json!({"sourceColumn":role,"sourceUnit":unit}),
        );
    }
    let mut binding = json!({"hardwareRef":"\u{001c}","sourceIdentity":null,"roles":roles});
    let mut request = healthy();
    request["rows"] = json!([]);
    let parsed = json::parse(&bytes(&binding)).unwrap();
    assert_eq!(
        bound::evaluate(RULE, &bytes(&request), &parsed, Some(&admission())).unwrap()
            ["equipmentId"],
        "\u{001c}"
    );
    for blank in ["\u{0085}", "\u{3000}"] {
        binding["hardwareRef"] = json!(blank);
        let parsed = json::parse(&bytes(&binding)).unwrap();
        assert_eq!(
            bound::evaluate(RULE, &bytes(&request), &parsed, Some(&admission()))
                .unwrap_err()
                .path,
            "/binding/hardwareRef"
        );
    }
    binding["hardwareRef"] = json!("valid");
    binding["sourceIdentity"] = json!({});
    let parsed = json::parse(&bytes(&binding)).unwrap();
    assert_eq!(
        bound::evaluate(RULE, &bytes(&request), &parsed, Some(&admission()))
            .unwrap_err()
            .path,
        "/binding/sourceIdentity"
    );
}
