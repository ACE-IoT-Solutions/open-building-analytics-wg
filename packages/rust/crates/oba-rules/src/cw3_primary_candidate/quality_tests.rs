//! Independent numeric quality counts/source priority, not candidate goldens.
use super::quality::{self, RoleQuality};
use serde_json::{json, Value};
use sha2::{Digest, Sha256};
fn capture(role: &RoleQuality) -> Value {
    json!({"valid":role.valid,"reasons":role.reasons,"validSampleCount":role.good,"invalidSampleCount":role.bad,"validCoverage":role.coverage,"qualityConfidence":role.confidence,"reasonCounts":role.reason_counts,"firstValidIndex":role.first,"lastValidIndex":role.last})
}
#[test]
fn first_seven_source_policy_hand_controls_and_frame_counts() {
    let root = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("_generated/test-fixtures");
    let bytes = std::fs::read(root.join(
        "docs/evidence/cw3-primary-native-private-20261217/_generated/typed-quality-controls.json",
    ))
    .unwrap();
    assert_eq!(
        format!("{:x}", Sha256::digest(&bytes)),
        "f9ecaac5b5e9f1dbdbe2b3b2389b873032b8ed61b76e14416c47b6e56dfaebe3"
    );
    let packet: Value = serde_json::from_slice(&bytes).unwrap();
    let output = std::env::var("OBA_CW3_QUALITY_OUTPUT").unwrap_or_else(|_| {
        format!(
            "/tmp/oba-cw3-quality-{}-{}",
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
    let mut role_results = Vec::new();
    let mut completed = 0;
    for case in packet["cases"].as_array().unwrap() {
        let role = case["role"].as_str().unwrap();
        let values = case["values"]
            .as_array()
            .unwrap()
            .iter()
            .map(Value::as_f64)
            .collect::<Vec<_>>();
        let result = quality::assess_role(role, &values).unwrap();
        assert_eq!(result.role, role);
        let actual = capture(&result);
        let passed = actual == case["expected"];
        std::fs::write(output.join(format!("{}.json",case["id"].as_str().unwrap())),serde_json::to_vec_pretty(&json!({"caseId":case["id"],"actual":actual,"expected":case["expected"],"pass":passed})).unwrap()).unwrap();
        assert!(
            passed,
            "{} first complete actual retained {}",
            case["id"],
            output.display()
        );
        completed += 1;
        if packet["frameHand"]["roleCaseIds"]
            .as_array()
            .unwrap()
            .contains(&case["id"])
        {
            role_results.push(result);
        }
    }
    assert_eq!(completed, 7);
    let frame = quality::assess_frame(role_results, 4).unwrap();
    assert_eq!(frame.roles.len(), 2);
    let actual = json!({"validSampleCount":frame.good,"invalidSampleCount":frame.bad,"validCoverage":frame.coverage,"qualityConfidence":frame.confidence,"firstValidIndex":frame.first,"lastValidIndex":frame.last,"reasonCounts":frame.reason_counts});
    let mut target = packet["frameHand"].clone();
    target.as_object_mut().unwrap().remove("roleCaseIds");
    let passed = actual == target;
    std::fs::write(
        output.join("frame.json"),
        serde_json::to_vec_pretty(&json!({"actual":actual,"expected":target,"pass":passed}))
            .unwrap(),
    )
    .unwrap();
    assert!(passed, "frame hand result retained {}", output.display());
}
