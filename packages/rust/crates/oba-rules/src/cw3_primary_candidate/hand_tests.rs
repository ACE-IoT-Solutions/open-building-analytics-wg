//! Full independent hand Assessment bodies; no public transport claim.
use super::{engine, physical, quality, raw, summary};
use serde_json::{json, Value};
use sha2::{Digest, Sha256};
fn bits(value: f64) -> Value {
    json!(format!("{:016x}", value.to_bits()))
}
fn quality(input: quality::FrameQuality) -> Value {
    let roles: Vec<_> = input
        .roles
        .into_iter()
        .map(|role| {
            json!({"role":role.role,
        "valid":role.valid,"reasons":role.reasons,"good":role.good,"bad":role.bad,
        "coverage":bits(role.coverage),"reason_counts":role.reason_counts,
        "first":role.first,"last":role.last,"confidence":bits(role.confidence)})
        })
        .collect();
    json!({"roles":roles,"good":input.good,"bad":input.bad,"coverage":bits(input.coverage),
        "reason_counts":input.reason_counts,"first":input.first,"last":input.last,
        "confidence":bits(input.confidence)})
}
fn summary(input: summary::Summary) -> Value {
    json!({"raw":input.raw,"confirmed":input.confirmed,"status":input.status,
        "tuple_fault_hours":bits(input.tuple_fault_hours),"fault_hours":bits(input.fault_hours),
        "fault_pct":bits(input.fault_pct),"sample_count":input.sample_count,
        "fault_sample_count":input.fault_sample_count,"active_sample_count":input.active_sample_count,
        "total_sample_count":input.total_sample_count,"active_hours_metric":input.active_hours_metric.map(bits),
        "notes":input.notes})
}
fn capture(input: engine::Assessment) -> Value {
    let gate=input.gate.map(|g|json!({"active":g.active,"name":g.name,"applied":g.applied,
        "source":g.source,"count":g.count,"coverage":bits(g.coverage),"missing":g.missing,"delay":g.delay.map(bits)}));
    json!({"status":input.status,"missing_roles":input.missing_roles,"gate":gate,
        "quality":input.quality.map(quality),"summary":input.summary.map(summary),
        "proof_source":input.proof_source,"quality_below_minimum":input.quality_below_minimum,
        "quality_confidence":input.quality_confidence.map(bits)})
}
#[test]
fn first_hand21_complete_assessments() {
    let root = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("bundle");
    let bytes = std::fs::read(
        root.join("docs/evidence/cw3-primary-native-private-20261217/_generated/typed-hand21.json"),
    )
    .unwrap();
    assert_eq!(
        format!("{:x}", Sha256::digest(&bytes)),
        "8c43f72d4d4bcf1bd8cda7ed794fde9d8018e9d91f3ca41dbfae5fa505047bfe"
    );
    let packet: Value = serde_json::from_slice(&bytes).unwrap();
    let output = std::env::var("OBA_CW3_HAND_OUTPUT").unwrap_or_else(|_| {
        format!(
            "/tmp/oba-cw3-hand21-{}-{}",
            std::process::id(),
            std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap()
                .as_nanos()
        )
    });
    let output = std::path::Path::new(&output);
    assert!(!output.exists());
    std::fs::create_dir_all(output).unwrap();
    let cases = packet["cases"].as_array().unwrap();
    assert_eq!(cases.len(), 21);
    for case in cases {
        let boundary = case["kind"] == "boundary";
        let params = if boundary {
            raw::Parameters {
                approach_max: 0.0,
                cw_approach: 0.0,
                excess_beyond_approach: 0.0,
                cw_slack: 0.0,
            }
        } else {
            raw::Parameters::default()
        };
        let config = engine::Configuration {
            raw: params,
            physical: physical::Parameters {
                require_operational_gate: 1.0,
                startup_delay_min: 10.0,
                minimum_active_coverage_pct: 5.0,
            },
            require_run_proof: Some(1.0),
            binding_resolved: true,
            confirm_seconds: case["confirmSeconds"].as_f64().unwrap(),
            poll_seconds: 900.0,
            minimum_valid_coverage: 0.5,
        };
        let input = engine::Input {
            ticks: case["clockSeconds"]
                .as_array()
                .unwrap()
                .iter()
                .map(|value| 1_704_067_200_000_000 + value.as_i64().unwrap() * 1_000_000)
                .collect(),
            columns: vec![
                (
                    "supply_condenser_water_temperature".into(),
                    vec![case["water"].as_f64(); 6],
                ),
                (
                    "weather_service_air_wet_bulb_temperature".into(),
                    vec![Some(20.0); 6],
                ),
                ("cooling_tower_fan_command".into(), vec![Some(1.0); 6]),
                (
                    "pump_operating_status".into(),
                    vec![case["pump"].as_f64(); 6],
                ),
                ("operating_status".into(), vec![Some(1.0); 6]),
            ],
            weather: None,
        };
        let actual = match engine::evaluate(
            raw::Rule::from_source_id(case["rule"].as_str().unwrap()).unwrap(),
            &input,
            &config,
        ) {
            Ok(value) => capture(value),
            Err(error) => json!({"developmentError":error.to_string()}),
        };
        let passed = actual == case["expected"];
        let id = case["caseId"].as_str().unwrap();
        std::fs::write(
            output.join(format!("{id}.json")),
            serde_json::to_vec_pretty(
                &json!({"caseId":id,"actual":actual,"expected":case["expected"],"pass":passed}),
            )
            .unwrap(),
        )
        .unwrap();
        assert!(
            passed,
            "FIRST complete hand body retained {}",
            output.display()
        );
    }
}
