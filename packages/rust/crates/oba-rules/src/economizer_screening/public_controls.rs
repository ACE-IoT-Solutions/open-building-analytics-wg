use super::*;
use serde_json::json;
#[test]
fn immutable_identity_checks_all_execution_metadata() {
    for n in 1..=6 {
        let id = format!("openfdd.econ-{n}");
        let t = trusted_rule(&id).unwrap();
        let card = json!({"id":id,"family":"openfdd","specVersion":"0.4.0",
            "pipeline":{"economizerScreening":{"profileId":PROFILE_ID,"sourceId":t["sourceId"],"pollSecondsParameter":"pollSeconds"}},
            "roles":t["roles"],"parameters":t["parameters"],"logic":{"kind":"procedural","steps":t["steps"]}});
        check_identity(&card, t).unwrap();
        for field in [
            "id",
            "family",
            "specVersion",
            "pipeline",
            "roles",
            "parameters",
            "logic",
        ] {
            let mut altered = card.clone();
            altered[field] = Value::Null;
            let error = check_identity(&altered, t).unwrap_err();
            assert_eq!(
                (error.code.as_str(), error.path.as_str()),
                ("invalid_configuration", format!("/card/{field}").as_str())
            );
            assert_eq!(error.sqlstate, None);
        }
        for field in ["profileId", "sourceId", "pollSecondsParameter"] {
            let mut altered = card.clone();
            altered["pipeline"]["economizerScreening"][field] = json!("wrong");
            let error = check_identity(&altered, t).unwrap_err();
            assert_eq!(
                (error.code.as_str(), error.path.as_str()),
                ("invalid_configuration", "/card/pipeline")
            );
            assert_eq!(error.sqlstate, None);
        }
        let mut altered = card.clone();
        altered["logic"]["kind"] = json!("expression");
        let error = check_identity(&altered, t).unwrap_err();
        assert_eq!(
            (error.code.as_str(), error.path.as_str()),
            ("invalid_configuration", "/card/logic")
        );
        let mut altered = card.clone();
        altered["logic"]["steps"] = json!([]);
        let error = check_identity(&altered, t).unwrap_err();
        assert_eq!(
            (error.code.as_str(), error.path.as_str()),
            ("invalid_configuration", "/card/logic")
        );
        altered["id"] = Value::Null;
        altered["family"] = Value::Null;
        altered["pipeline"] = Value::Null;
        let error = check_identity(&altered, t).unwrap_err();
        assert_eq!(
            (error.code.as_str(), error.path.as_str()),
            ("invalid_configuration", "/card/id")
        );
    }
}
#[test]
fn ordinary_availability_then_closed_profile_before_request_data() {
    for (id, code) in [
        ("g36.mzvav.fc01", "unknown_rule"),
        ("g36.fcu.fc01", "not_implemented"),
        ("unknown.economizer", "unknown_rule"),
    ] {
        for request in [
            Value::Null,
            json!({"params":false,"frame":"bad","economizerBinding":null}),
        ] {
            let error = preflight_request(id, &request).unwrap_err();
            assert_eq!(
                (error.code.as_str(), error.path.as_str()),
                (code, "/ruleId")
            );
            assert_eq!(error.sqlstate, None);
            let error = evaluate_request(id, &request).unwrap_err();
            assert_eq!(
                (error.code.as_str(), error.path.as_str()),
                (code, "/ruleId")
            );
        }
    }
}
fn binding(n: usize) -> Value {
    let m = &config::metadata(n)["registry"];
    let mut roles = serde_json::Map::new();
    for r in m["required_roles"]
        .as_array()
        .unwrap()
        .iter()
        .chain(m["optional_roles"].as_array().unwrap())
    {
        roles.insert(r.as_str().unwrap().into(), r.clone());
    }
    let mut b = json!({"equipmentId":"01","sourceRoleColumns":roles,"resolvedProofProvenance":{"role":"operating_status","basis":"configuration control"}});
    if n == 3 || n == 6 {
        b["weatherAssociation"] =
            json!({"siteId":"s","historyEquipmentId":"01","source":"control"});
    }
    if n == 5 {
        b["preheatCoilBinding"] = json!({"coilId":"c","heatingCommandRole":"heating_valve_position_command","leavingAirTemperatureRole":"preheat_heating_coil_outlet_air_temperature","sameCoil":true,"evidenceRef":"control"});
    }
    b
}
#[test]
fn configuration_prefix_has_no_history_or_weather_decoding() {
    for n in 1..=6 {
        let id = format!("openfdd.econ-{n}");
        let b = binding(n);
        configuration(&id, None, &b, None).unwrap();
        assert_eq!(
            configuration(&id, Some(&json!(false)), &Value::Null, Some(&json!({})))
                .err()
                .unwrap()
                .code,
            "invalid_parameter"
        );
        assert_eq!(
            configuration(&id, None, &Value::Null, None)
                .err()
                .unwrap()
                .code,
            "invalid_binding"
        );
        if n == 3 || n == 6 {
            configuration(&id, None, &b, Some(&json!({"timestamps":["bad"]}))).unwrap();
            let mut missing = b.clone();
            missing
                .as_object_mut()
                .unwrap()
                .remove("weatherAssociation");
            assert_eq!(
                configuration(&id, None, &missing, None).err().unwrap().code,
                "invalid_binding"
            );
        } else {
            assert_eq!(
                configuration(&id, None, &b, Some(&json!({})))
                    .err()
                    .unwrap()
                    .code,
                "invalid_binding"
            );
        }
    }
    let mut coil = binding(5);
    coil["preheatCoilBinding"]["sameCoil"] = json!(1);
    assert_eq!(
        configuration("openfdd.econ-5", None, &coil, None)
            .err()
            .unwrap()
            .code,
        "invalid_binding"
    );
}
