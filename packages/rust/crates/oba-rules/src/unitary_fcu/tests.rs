use super::*;
    use serde_json::{json, Value};
    fn request() -> Value {
        json!({"transportId":admit::T,"policyId":admit::P,"equipmentId":"unit","unitaryBinding":{"family":"fcu","hardwareId":"unit","heatingInstalled":true,"coolingInstalled":true,"proof":{"column":"proof","domain":[0,1],"scope":"own","fallback":null},"coils":{"heating":{"installed":true,"commandColumn":"heat"},"cooling":{"installed":true,"commandColumn":"cool"}},"operatorSuppression":{"column":"suppress","scope":"condition","domain":[0,1],"missing":"unknown"},"servedGroups":{"ids":["zone"],"latestModeChangedColumn":"mode","coverage":"all"}},"timestampsUtc":["2026-01-01T00:00:00Z","2026-01-01T00:01:00Z"],"columns":{"proof":[1,1],"suppress":[0,0],"heat":[100,100],"cool":[0,0],"mode":[0,0],"S":[10,10],"SP":[20,20]},"parameters":{"alarmDelaySeconds":0,"modeDelaySeconds":0},"measurementWindowsSeconds":{"S":0}})
    }
    #[test]
    fn preflight_before_json() {
        assert_eq!(
            evaluate_candidate("bad", "not json")["error"]["code"],
            "unknown_rule"
        );
    }
    #[test]
    fn strict_literals() {
        for raw in [
            "{\"a\":1,\"a\":2}",
            "{\"a\":1,\"\\u0061\":2}",
            "{\"a\":\"\\ud800\"}",
            "[01]",
            "NaN",
            "{} {}",
        ] {
            assert!(json::parse(raw).is_err(), "{raw}")
        }
        assert!(json::parse("{\"$serde_json::private::Number\":\"1\"}")
            .unwrap()
            .is_object());
    }
    #[test]
    fn clock_microseconds() {
        assert_eq!(admit::clock("1970-01-01T00:00:00.000001Z"), Some(1));
        assert!(admit::clock("2025-02-29T00:00:00Z").is_none());
        assert_eq!(
            admit::clock("2000-02-29T00:00:00Z").unwrap()
                - admit::clock("2000-02-28T00:00:00Z").unwrap(),
            86_400_000_000
        );
    }
    #[test]
    fn immediate_hand_predicate() {
        let r = evaluate_candidate("g36.fcu.fc02", &request().to_string());
        assert_eq!(r["result"]["raw"], json!([true, true]));
        assert_eq!(r["result"]["summary"]["faultSeconds"], 60.);
        assert_eq!(r["trace"]["segments"].as_array().unwrap().len(), 1);
    }
    #[test]
    fn current_hole_even_zero_window() {
        let mut v = request();
        v["columns"]["S"][0] = json!("10");
        let r = evaluate_candidate("g36.fcu.fc02", &v.to_string());
        assert_eq!(r["result"]["raw"][0], Value::Null);
    }
    #[test]
    fn suppression_preserves_hidden_raw() {
        let mut v = request();
        v["columns"]["suppress"] = json!([1, 0]);
        let r = evaluate_candidate("g36.fcu.fc02", &v.to_string());
        assert_eq!(r["result"]["raw"], json!([true, true]));
        assert_eq!(r["result"]["confirmed"], json!([null, true]));
        assert_eq!(r["result"]["summary"]["reason"], "operator_suppressed");
    }
    #[test]
    fn independent_window_warmup() {
        let mut v = request();
        v["measurementWindowsSeconds"]["S"] = json!(60);
        let r = evaluate_candidate("g36.fcu.fc02", &v.to_string());
        assert_eq!(r["result"]["raw"], json!([null, true]));
        assert_eq!(r["trace"]["processedMeans"]["S"][1]["value"], 10.);
    }
    #[test]
    fn shape_before_identity() {
        let mut v = request();
        v["columns"]["equipment_id"] = json!(["wrong", "wrong"]);
        v["columns"]["zzz"] = json!([]);
        let r = evaluate_candidate("g36.fcu.fc02", &v.to_string());
        assert_eq!(r["error"]["path"], "/columns/zzz");
    }
    #[test]
    fn clock_before_identity() {
        let mut v = request();
        v["columns"]["equipment_id"] = json!(["wrong", "wrong"]);
        v["timestampsUtc"][1] = json!("2026-01-01T00:01:00.000001Z");
        let r = evaluate_candidate("g36.fcu.fc02", &v.to_string());
        assert_eq!(r["error"]["path"], "/timestampsUtc/1");
    }
    #[test]
    fn numeric_underflow_sign() {
        let x = json::parse("-1e-999").unwrap().as_f64().unwrap();
        assert!(x == 0. && x.is_sign_negative());
    }

    #[test]
    fn event_test_start_inside_interval() {
        let mut v = request();
        let t = admit::clock("2026-01-01T00:00:00Z").unwrap() as f64 / 1e6;
        v["parameters"]["alarmDelaySeconds"] = json!(1800);
        v["parameters"]["testModeStartedAt"] = json!(t + 12.5);
        let r = evaluate_candidate("g36.fcu.fc02", &v.to_string());
        assert_eq!(r["trace"]["segments"][0]["faultSeconds"], 0.);
        assert_eq!(r["trace"]["segments"][1]["faultSeconds"], 47.5);
        assert_eq!(r["trace"]["segments"][1]["event"], "test_start");
    }
    #[test]
    fn neutral_cooling_geometry_sign() {
        let mut v = request();
        v["columns"]["heat"] = json!([0, 0]);
        v["columns"]["S"] = json!([10, 10]);
        v["columns"]["R"] = json!([11, 11]);
        v["unitaryBinding"]["returnSensorInstalled"] = json!(true);
        v["unitaryBinding"]["temperatureGeometry"] = json!({"qualifiedOwnFCU":true,"coilPath":"cooling","returnSensor":"inletStation","supplySensor":"outletStation","pairIncludesFan":true,"nominalPhysicalFanRiseK":0.5,"includedFanRiseK":0.5});
        v["measurementWindowsSeconds"]["R"] = json!(0);
        let r = evaluate_candidate("g36.fcu.fc04", &v.to_string());
        assert_eq!(r["result"]["raw"], json!([true, true]));
    }

    #[test]
    fn cooling_current_target_sign() {
        let mut v = request();
        v["columns"]["heat"] = json!([0, 0]);
        v["columns"]["cool"] = json!([99, 99]);
        v["columns"]["S"] = json!([22, 21]);
        let r = evaluate_candidate("g36.fcu.fc03", &v.to_string());
        assert_eq!(r["result"]["raw"], json!([true, false]));
    }
    #[test]
    fn neutral_heating_geometry_sign() {
        let mut v = request();
        v["columns"]["heat"] = json!([0, 0]);
        v["columns"]["S"] = json!([12, 12]);
        v["columns"]["R"] = json!([10, 10]);
        v["unitaryBinding"]["returnSensorInstalled"] = json!(true);
        v["unitaryBinding"]["temperatureGeometry"] = json!({"qualifiedOwnFCU":true,"coilPath":"heating","returnSensor":"a","supplySensor":"b","pairIncludesFan":true,"nominalPhysicalFanRiseK":0.5,"includedFanRiseK":0.5});
        v["measurementWindowsSeconds"]["R"] = json!(0);
        let r = evaluate_candidate("g36.fcu.fc05", &v.to_string());
        assert_eq!(r["result"]["raw"], json!([true, true]));
    }
    #[test]
    fn transition_full_hour() {
        let mut v = request();
        let ts: Vec<_> = (0..=60)
            .map(|i| format!("2026-01-01T{:02}:{:02}:00Z", i / 60, i % 60))
            .collect();
        v["timestampsUtc"] = json!(ts);
        v["columns"] = json!({"proof":vec![1;61],"suppress":vec![0;61],"mode":vec![0;61],"cool":vec![0;61],"heat":vec![100;61]});
        v["columns"]["heat"][0] = json!(0);
        v["measurementWindowsSeconds"] = json!({});
        v["parameters"]["maxTransitions"] = json!(0);
        let r = evaluate_candidate("g36.fcu.fc01", &v.to_string());
        assert_eq!(r["trace"]["transitionCount"][59], Value::Null);
        assert_eq!(r["trace"]["transitionCount"][60], 1);
        assert_eq!(r["result"]["raw"][60], true);
    }
    #[test]
    fn suppression_does_not_hide_unknown_context() {
        let mut v = request();
        v["columns"]["heat"][0] = Value::Null;
        v["columns"]["suppress"][0] = json!(1);
        let r = evaluate_candidate("g36.fcu.fc02", &v.to_string());
        assert_eq!(r["result"]["summary"]["reason"], "unknown_context");
    }

    #[test]
    fn actual_cut_recomputes_bank_readiness() {
        let mut v = request();
        v["timestampsUtc"] = json!([
            "2026-01-01T00:00:00Z",
            "2026-01-01T00:01:00Z",
            "2026-01-01T00:02:00Z"
        ]);
        v["columns"] = json!({"proof":[1,1,1],"suppress":[0,0,0],"mode":[0,0,0],"heat":[100,100,100],"cool":[0,0,0],"S":[10,30,30],"SP":[20,20,20]});
        let t = admit::clock("2026-01-01T00:00:00Z").unwrap() as f64 / 1e6;
        v["parameters"]["testModeStartedAt"] = json!(t + 90.);
        v["measurementWindowsSeconds"]["S"] = json!(90.);
        let r = evaluate_candidate("g36.fcu.fc02", &v.to_string());
        assert_eq!(r["result"]["raw"][1], Value::Null);
        assert_eq!(r["trace"]["segments"][2]["raw"], true);
        assert_eq!(r["trace"]["segments"][2]["faultSeconds"], 30.);
    }
    #[test]
    fn structural_no_context_fold() {
        let mut v = request();
        v["unitaryBinding"]["heatingInstalled"] = json!(false);
        v["unitaryBinding"]["coils"]["heating"] = json!({"installed":false});
        v["columns"] = json!({});
        let r = evaluate_candidate("g36.fcu.fc02", &v.to_string());
        assert_eq!(r["result"]["summary"]["reason"], "structural_unavailable");
        assert_eq!(r["trace"]["state"][0]["reason"], "structural_unavailable");
        assert_eq!(r["trace"]["segments"], json!([]));
    }
    #[test]
    fn overflow_command_is_invalid_not_missing() {
        let raw = request()
            .to_string()
            .replace(r#""heat":[100,100]"#, r#""heat":[1e999,100]"#);
        let r = evaluate_candidate("g36.fcu.fc02", &raw);
        assert_eq!(r["trace"]["state"][0]["reason"], "invalid_command");
    }
