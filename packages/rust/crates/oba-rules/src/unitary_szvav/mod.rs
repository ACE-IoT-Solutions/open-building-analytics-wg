//! Derived-state educational screening with explicit, independently scoped capability.
mod arithmetic;

mod admission;
mod bank;
mod clock;
mod columns;
mod flow;
mod fold;
mod output;
#[cfg(test)]
#[allow(dead_code)]
mod owner_reference;
mod predicate;
mod retention;
#[cfg(test)]
mod retention_reference_bank;
#[cfg(test)]
mod retention_reference_fold;
#[cfg(test)]
mod retention_tests;
mod schema;
mod state;
mod strict;
#[cfg(test)]
mod typed_owner_tests;
fn evaluate_typed_candidate(id: &str, raw: &str) -> Result<output::Output, serde_json::Value> {
    admission::admit(id, raw).map(|request| fold::evaluate(id, request))
}
fn evaluate_candidate(id: &str, raw: &str) -> serde_json::Value {
    match evaluate_typed_candidate(id, raw) {
        Ok(value) => serde_json::to_value(value).expect("native complete output"),
        Err(error) => error,
    }
}
#[cfg(test)]
mod integration_tests {
    use super::*;
    use serde_json::json;
    pub(super) fn request() -> serde_json::Value {
        json!({"transportId":admission::TRANSPORT,"policyId":admission::POLICY,"equipmentId":"unit",
        "unitaryBinding":{"family":"szvav","hardwareId":"unit","heatingInstalled":true,"coolingInstalled":true,"MATInstalled":true,
        "proof":{"column":"proof","domain":[0,1],"scope":"own unit","fallback":null},"coils":{"heating":{"installed":true,"commandColumn":"H"},"cooling":{"installed":true,"commandColumn":"C"}},
        "operatorSuppression":{"column":"suppression","scope":"condition","domain":[0,1],"missing":"unknown"},"servedGroups":{"ids":["group"],"latestModeChangedColumn":"mode","coverage":"all"},
        "outdoorTopology":{"kind":"commonOA","damperColumn":"D","minimumEndpoint":{"column":"minimum","unit":"%"}},
        "outdoorTemperatureReference":{"scope":"local","nominalAllowanceK":1,"commissionedFixtureOverride":"declared installation"},
        "method":"thermalRatio","totalFlow":{"source":"measured","column":"flow","unit":"m³/s","scope":"own unit"},"activeMinimumDemand":{"column":"demand","unit":"m³/s","scope":"own unit"}},
        "timestampsUtc":["1970-01-01T00:00:00.0Z","1970-01-01T00:01:00.0Z"],
        "columns":{"proof":[1,1],"suppression":[0,0],"mode":[0,0],"H":[99,99],"C":[0,0],"D":[20,20],"minimum":[20,20],"M":[15,15],"O":[0,0],"R":[20,20],"S":[10,10],"SP":[20,20],"CSP":[12,12],"flow":[1,1],"demand":[0.25,0.25]},
        "parameters":{"modeDelaySeconds":0,"alarmDelaySeconds":0},"measurementWindowsSeconds":{}})
    }
    #[test]
    fn all_fourteen_source_only_shapes_and_original_clocks() {
        for condition in 2..=15 {
            let id = format!("g36.szvav.fc{condition:02}");
            let mut r = request();
            if condition >= 14 {
                r["unitaryBinding"]["referenceStations"] = json!({"enteringColumn":"enter","leavingColumn":"leave","path":if condition==14{"own cooling coil"}else{"own heating coil"},"physicalQualification":"qualified pair","exactOntologyPortClaim":false,"includedFanRiseK":0.5,"sensorErrors":"explicit installation allowances"});
                for key in if condition == 14 {
                    ["eCE", "eCL"]
                } else {
                    ["eHE", "eHL"]
                } {
                    r["parameters"][key] = json!(1);
                }
                r["columns"]["enter"] = json!([10, 10]);
                r["columns"]["leave"] = json!([12, 12]);
            }
            let response = evaluate_candidate(&id, &r.to_string());
            assert!(response.get("error").is_none(), "{id}: {response}");
            assert_eq!(response["trace"]["timestampUtc"], r["timestampsUtc"]);
            assert_eq!(response["result"]["raw"].as_array().unwrap().len(), 2);
            assert_eq!(response["trace"]["segments"].as_array().unwrap().len(), 1);
        }
    }
    #[test]
    fn unknown_identity_precedes_raw_decoding() {
        assert_eq!(
            evaluate_candidate("unknown", "not json")["error"]["code"],
            "unknown_rule"
        );
    }
    #[test]
    fn only_real_controls_cut_held_intervals() {
        let mut r = request();
        r["measurementWindowsSeconds"]["S"] = json!(0);
        r["parameters"]["alarmDelaySeconds"] = json!(30);
        let result = evaluate_candidate("g36.szvav.fc07", &r.to_string());
        assert_eq!(result["trace"]["segments"].as_array().unwrap().len(), 1);
        assert_eq!(result["result"]["summary"]["faultSeconds"], 0.0);
        r["parameters"]["modeDelaySeconds"] = json!(1800);
        r["parameters"]["testModeStartedAt"] = json!(15);
        r["parameters"]["testModeDurationSeconds"] = json!(30);
        let result = evaluate_candidate("g36.szvav.fc07", &r.to_string());
        let segments = result["trace"]["segments"].as_array().unwrap();
        assert_eq!(segments.len(), 3);
        assert_eq!(segments[1]["event"], "test_start");
        assert_eq!(segments[2]["event"], "test_end");
        assert_eq!(result["result"]["summary"]["faultSeconds"], 30.0);
    }
    #[test]
    fn structural_omission_does_not_fold_or_require_history() {
        let mut r = request();
        r["unitaryBinding"]["heatingInstalled"] = json!(false);
        r["unitaryBinding"]["coils"]["heating"] = json!({"installed":false});
        r["columns"] = json!({});
        let result = evaluate_candidate("g36.szvav.fc07", &r.to_string());
        assert_eq!(
            result["result"]["summary"]["reason"],
            "structural_unavailable"
        );
        assert_eq!(result["trace"]["segments"], json!([]));
        assert_eq!(result["result"]["raw"], json!([null, null]));
    }
    #[test]
    fn unselected_station_does_not_require_history() {
        let r = request();
        let reference = evaluate_candidate("g36.szvav.fc06", &r.to_string());
        let mut with_station = r;
        with_station["unitaryBinding"]["outdoorFlowStation"] =
            json!({"column":"unused.station","unit":"m³/s","scope":"valid unused qualification"});
        assert_eq!(
            evaluate_candidate("g36.szvav.fc06", &with_station.to_string()),
            reference
        );
    }
}

mod public;
pub use public::{
    ensure_available, evaluate_request, reject_generic, IMPLEMENTATION_PATH, TRANSPORT_ID,
};

mod owner;
pub use owner::{evaluate_owned_result, view_error, SzvavResultOwner};
