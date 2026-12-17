//! First native scalar profile against original saved bytes, no tolerance.
use super::{float_repr, weather_math};
use serde_json::{json, Value};
use sha2::{Digest, Sha256};
fn call(name: &str, dry: Option<f64>, rh: Option<f64>) -> Option<f64> {
    match name {
        "dewpoint" => weather_math::dewpoint(dry, rh),
        "wetbulb" => weather_math::wetbulb(dry, rh),
        _ => panic!("frozen target"),
    }
}
#[test]
fn first_original_scalar_bits_then_independent_clip_properties() {
    let root = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("_generated/test-fixtures");
    let bytes=std::fs::read(root.join("docs/evidence/cw3-primary-native-private-20261217/_generated/typed-weather-math-controls.json")).unwrap();
    assert_eq!(
        format!("{:x}", Sha256::digest(&bytes)),
        "ad09b32018746d76bf45984d1305315cf4c0f85f978dcaa29834e6799a937ae6"
    );
    let packet: Value = serde_json::from_slice(&bytes).unwrap();
    let out = std::env::var("OBA_CW3_WEATHER_MATH_OUTPUT").unwrap_or_else(|_| {
        format!(
            "/tmp/oba-cw3-weather-math-{}-{}",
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
    let mut completed = 0;
    for case in packet["cases"].as_array().unwrap() {
        let value = call(
            case["function"].as_str().unwrap(),
            case["drySourceDegC"].as_f64(),
            case["humiditySourcePct"].as_f64(),
        )
        .unwrap();
        let actual = float_repr::captured(value);
        let passed = actual == case["expectedOriginal"];
        std::fs::write(out.join(format!("{}.json",case["id"].as_str().unwrap())),serde_json::to_vec_pretty(&json!({"caseId":case["id"],"actual":actual,"expected":case["expectedOriginal"],"pass":passed,"scope":"FIRST scalar f64 native profile, no portability/tolerance claim"})).unwrap()).unwrap();
        assert!(
            passed,
            "{}; first actual preserved in {}",
            case["id"],
            out.display()
        );
        completed += 1;
    }
    assert_eq!(completed, 2);
    for property in packet["handProperties"].as_array().unwrap() {
        let function = property["function"].as_str().unwrap();
        if function == "both" {
            for function in ["dewpoint", "wetbulb"] {
                assert!(call(function, None, Some(50.0)).is_none());
                assert!(call(function, Some(20.0), None).is_none());
            }
        } else {
            let pair = property["humidityPairPct"].as_array().unwrap();
            let left = call(function, Some(20.0), pair[0].as_f64()).unwrap();
            let right = call(function, Some(20.0), pair[1].as_f64()).unwrap();
            assert_eq!(left.to_bits(), right.to_bits());
        }
    }
    std::fs::write(out.join("receipt.json"),serde_json::to_vec_pretty(&json!({"originalScalarCases":2,"clipProperties":4,"missingInputProperties":4,"sourceCalls":0,"scope":"scalar profile only, not whole/weather/output portability qualification"})).unwrap()).unwrap();
}
