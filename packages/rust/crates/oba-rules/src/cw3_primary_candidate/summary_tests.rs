//! Independent hand finalization controls; no supplied assessments in public API.
use super::{
    float_repr,
    scalar::{Cell, Kind},
    summary::{self, Input},
    time::Index,
};
use serde_json::{json, Value};
use sha2::{Digest, Sha256};
fn number(value: &Value) -> f64 {
    let Kind::Float(number) = Cell::from_capture(&json!({"type":"float","hex":value["hex"]}))
        .unwrap()
        .kind
    else {
        panic!("float")
    };
    number
}
fn flags(value: &Value) -> Vec<bool> {
    value
        .as_array()
        .unwrap()
        .iter()
        .map(|value| value.as_bool().unwrap())
        .collect()
}
#[test]
fn first_four_independent_clock_and_summary_controls() {
    let root = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("_generated/test-fixtures");
    let body = std::fs::read(root.join(
        "docs/evidence/cw3-primary-native-private-20261217/_generated/typed-summary-controls.json",
    ))
    .unwrap();
    assert_eq!(
        format!("{:x}", Sha256::digest(&body)),
        "c7bf607c9abdec176eb9dbd778862dc03ef3c297c28397cfcbe340074a843da8"
    );
    let packet: Value = serde_json::from_slice(&body).unwrap();
    let out = std::env::var("OBA_CW3_SUMMARY_OUTPUT").unwrap_or_else(|_| {
        format!(
            "/tmp/oba-cw3-summary-{}-{}",
            std::process::id(),
            std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap()
                .as_nanos()
        )
    });
    let out = std::path::Path::new(&out);
    assert!(!out.exists());
    std::fs::create_dir_all(out).unwrap();
    let mut count = 0;
    for case in packet["cases"].as_array().unwrap() {
        let index = Index::Datetime {
            ticks: case["ticks"]
                .as_array()
                .unwrap()
                .iter()
                .map(|value| Some(value.as_i64().unwrap()))
                .collect(),
            ticks_per_second: case["ticksPerSecond"].as_i64().unwrap(),
        };
        let (raw, active, assessed) = (
            flags(&case["rawInput"]),
            flags(&case["active"]),
            flags(&case["assessed"]),
        );
        let result = summary::finalize(Input {
            index: &index,
            raw: &raw,
            active: Some(&active),
            assessed: Some(&assessed),
            poll_seconds: number(&case["pollSeconds"]),
            confirm_seconds: number(&case["confirmSeconds"]),
        });
        let actual = match result {
            Ok(value) => {
                json!({"raw":value.raw,"confirmed":value.confirmed,"status":value.status,"tupleFaultHours":float_repr::captured(value.tuple_fault_hours),"faultHours":float_repr::captured(value.fault_hours),"faultPct":float_repr::captured(value.fault_pct),"activeHoursMetric":value.active_hours_metric.map(float_repr::captured),"sampleCount":value.sample_count,"totalSampleCount":value.total_sample_count,"faultSampleCount":value.fault_sample_count,"activeSampleCount":value.active_sample_count,"notes":value.notes})
            }
            Err(summary::Error::Clock(error)) => json!({"developmentFailure":format!("{error:?}")}),
            Err(summary::Error::Numeric(error)) => {
                json!({"developmentFailure":format!("{error:?}")})
            }
            Err(error) => json!({"developmentFailure":format!("{error:?}")}),
        };
        let mut target = case["expected"].clone();
        for name in [
            "tupleFaultHours",
            "faultHours",
            "faultPct",
            "activeHoursMetric",
        ] {
            target[name]
                .as_object_mut()
                .unwrap()
                .insert("type".into(), json!("float"));
            target[name]
                .as_object_mut()
                .unwrap()
                .insert("finite".into(), json!(true));
        }
        let passed = actual == target;
        std::fs::write(
            out.join(format!("{}.json", case["id"].as_str().unwrap())),
            serde_json::to_vec_pretty(
                &json!({"caseId":case["id"],"actual":actual,"expected":target,"pass":passed}),
            )
            .unwrap(),
        )
        .unwrap();
        assert!(
            passed,
            "{}; first complete body retained {}",
            case["id"],
            out.display()
        );
        count += 1;
    }
    assert_eq!(count, 4);
}
