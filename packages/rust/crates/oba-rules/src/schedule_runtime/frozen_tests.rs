use super::*;
#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn marker_is_object() {
        let v = decode(r#"{"$serde_json::private::Number":"1"}"#).unwrap();
        assert!(v.is_object());
    }
    #[test]
    fn lexical_infinity_refused() {
        assert_eq!(run("NaN")["error"]["kind"], "request_shape");
    }
}
#[cfg(test)]
mod scientific_tests {
    use super::*;
    fn request(rule: &str, columns: Value, params: Value, minutes: &[u32]) -> Value {
        let times: Vec<_> = minutes
            .iter()
            .map(|m| format!("2026-01-01T{:02}:{:02}:00Z", m / 60, m % 60))
            .collect();
        json!({"profile":PROFILE,"ruleId":rule,"equipment":{"id":"x","kind":"ahu","siteId":"s","bindingWitness":"hand arithmetic"},"timestampsUtc":times,"columns":columns,"params":params,"pollSeconds":60})
    }
    fn evaluate(v: Value) -> Value {
        run(&v.to_string())
    }
    #[test]
    fn inclusive_confirmation_credits_whole_interval() {
        let r = evaluate(request(
            "SCHED-1",
            json!({"occupancy_status":["off","off","off"],"supply_fan_operating_status":[1,1,1]}),
            json!({}),
            &[0, 15, 30],
        ));
        assert_eq!(r["trace"]["confirmed"], json!([false, true, true]));
        assert_eq!(r["summary"]["fault_pct"].as_f64(), Some(50.0));
    }
    #[test]
    fn motor_first_nonnull_off_blocks_lower_on() {
        let r = evaluate(request(
            "SCHED-MOTOR-OFFHRS",
            json!({"occupancy_status":["off","off"],"zone_satisfied_fraction":[100,100],"supply_fan_operating_status":[0,0],"pump_operating_status":[1,1]}),
            json!({"confirm_seconds":0}),
            &[0, 10],
        ));
        assert_eq!(r["trace"]["raw"], json!([false, false]));
        assert_eq!(r["summary"]["fault_pct"].as_f64(), Some(0.0));
    }
    #[test]
    fn unknown_motor_has_no_coverage() {
        let r = evaluate(request(
            "SCHED-MOTOR-OFFHRS",
            json!({}),
            json!({}),
            &[0, 10],
        ));
        assert_eq!(r["summary"]["covered_hours"].as_f64(), Some(0.0));
        assert!(r["summary"]["fault_pct"].is_null());
    }
    #[test]
    fn always_on_requires_completeness() {
        let r = evaluate(request(
            "SCHED-247",
            json!({"supply_fan_operating_status":[1,1]}),
            json!({}),
            &[0, 60],
        ));
        assert_eq!(r["summary"]["assessment"], "insufficient_proof");
        assert!(r["summary"]["fault_hours"].is_null());
    }
    #[test]
    fn completed_short_event_is_at_last_on_sample() {
        let r = evaluate(request(
            "SHORT-CYCLE",
            json!({"boiler_operating_status":[0,1,0]}),
            json!({"min_short_cycles":1}),
            &[0, 1, 2],
        ));
        assert_eq!(r["trace"]["raw"], json!([false, true, true]));
        assert_eq!(r["summary"]["fault_pct"].as_f64(), Some(50.0));
    }
    #[test]
    fn missing_proof_cycle_bridges_but_coverage_does_not() {
        let r = evaluate(request(
            "SHORT-CYCLE",
            json!({"boiler_operating_status":[0,1,null,0]}),
            json!({"min_short_cycles":1}),
            &[0, 1, 2, 3],
        ));
        assert_eq!(r["trace"]["raw"], json!([false, true, false, true]));
        assert_eq!(
            r["trace"]["countedSeconds"]
                .as_array()
                .unwrap()
                .iter()
                .map(|v| v.as_f64().unwrap())
                .collect::<Vec<_>>(),
            vec![60., 60., 0., 0.]
        );
    }
    #[test]
    fn numeric_constant_order_guard() {
        let r = evaluate(request(
            "SCHED-MOTOR-OFFHRS",
            json!({"occupancy_status":["off","off"],"zone_satisfied_fraction":[30,30],"supply_fan_operating_status":[1,1]}),
            json!({"zone_sat_fraction":0.3,"confirm_seconds":0}),
            &[0, 10],
        ));
        assert_eq!(r["trace"]["raw"], json!([true, true]));
    }
}
#[cfg(test)]
mod partial_test {
    use super::*;
    #[test]
    fn alternating_partial_closures_create_two_seen_short_cycles() {
        let times: Vec<_> = (0..6).map(|i| format!("2026-01-01T00:0{i}:00Z")).collect();
        let request = json!({"profile":PROFILE,"ruleId":"SHORT-CYCLE","equipment":{"id":"x","kind":"boiler","siteId":"s","bindingWitness":"source chain parity"},"timestampsUtc":times,"columns":{"boiler_operating_status":[0,0.5,0.5,0.5,0.5,0]},"params":{"min_short_cycles":2},"pollSeconds":60});
        let result = run(&request.to_string());
        assert_eq!(
            result["trace"]["raw"],
            json!([false, false, false, false, true, true])
        );
        assert_eq!(result["summary"]["fault_pct"].as_f64(), Some(20.0));
    }
}

#[cfg(test)]
mod number_route_tests {
    use super::*;
    fn request(history: &str, params: &str) -> String {
        format!(
            r#"{{"profile":"{}","ruleId":"SCHED-1","equipment":{{"id":"x","kind":"ahu","siteId":"s","bindingWitness":"source-number-route"}},"timestampsUtc":["2026-01-01T00:00:00Z"],"columns":{{"occupancy_status":[{}]}},"params":{},"pollSeconds":60}}"#,
            PROFILE, history, params
        )
    }
    #[test]
    fn history_number_underflow_is_refused() {
        let result = run(&request("1e-999", "{}"));
        assert_eq!(result["error"]["kind"], "value");
        assert_eq!(result["error"]["path"], "/columns/occupancy_status/0");
        assert_eq!(
            result["error"]["message"],
            "Numeric role cells must be finite float8 numbers or null."
        );
    }
    #[test]
    fn string_underflow_is_admitted_helper_null() {
        let result = run(&request(r#""1e-999""#, "{}"));
        assert!(result.get("error").is_none());
        assert_eq!(result["trace"]["raw"], json!([false]));
    }
    #[test]
    fn control_underflow_is_range_checked_as_zero() {
        let result = run(&request("0", r#"{"confirm_seconds":1e-999}"#));
        assert!(result.get("error").is_none());
        let result = run(&request("0", r#"{"comfort_low":1e-999}"#));
        assert_eq!(result["error"]["kind"], "parameter");
        assert_eq!(result["error"]["path"], "/params/comfort_low");
    }
    #[test]
    fn exact_zero_and_nonzero_subnormal_are_admitted() {
        for token in ["-0.000e-999", "5e-324"] {
            let result = run(&request(token, "{}"));
            assert!(result.get("error").is_none(), "{token}");
        }
    }
}
