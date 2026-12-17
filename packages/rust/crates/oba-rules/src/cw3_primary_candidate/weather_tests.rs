//! Hand calendar/age/precedence controls, not candidate-derived expected values.
use super::weather::{self, Error};
use serde_json::{json, Value};
use sha2::{Digest, Sha256};
fn ticks(value: &Value) -> Vec<i64> {
    value
        .as_array()
        .unwrap()
        .iter()
        .map(|v| v.as_i64().unwrap())
        .collect()
}
#[test]
fn first_seven_full_range_exact_microtick_alignment_controls() {
    let root = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("_generated/test-fixtures");
    let bytes = std::fs::read(root.join(
        "docs/evidence/cw3-primary-native-private-20261217/_generated/typed-asof-controls.json",
    ))
    .unwrap();
    assert_eq!(
        format!("{:x}", Sha256::digest(&bytes)),
        "ee1bd49b85802d0fae2f133850fecac99ac62a9c3ab5a732625e116bb1b16d11"
    );
    let packet: Value = serde_json::from_slice(&bytes).unwrap();
    let output = std::env::var("OBA_CW3_ASOF_OUTPUT").unwrap_or_else(|_| {
        format!(
            "/tmp/oba-cw3-asof-{}-{}",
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
    let mut completed = 0;
    for case in packet["cases"].as_array().unwrap() {
        let columns = case["columns"]
            .as_object()
            .unwrap()
            .iter()
            .map(|(name, values)| {
                (
                    name.clone(),
                    values
                        .as_array()
                        .unwrap()
                        .iter()
                        .map(Value::as_f64)
                        .collect(),
                )
            })
            .collect::<Vec<_>>();
        let result = weather::asof(
            &ticks(&case["targetTicks"]),
            &ticks(&case["weatherTicks"]),
            &columns,
        )
        .unwrap();
        let actual:serde_json::Map<String,Value>=result.into_iter().map(|column| {
            (column.name,json!({"usable":column.usable,"latest":column.latest,"ageMicros":column.age_micros}))
        }).collect();
        let actual = Value::Object(actual);
        let passed = actual == case["expected"];
        std::fs::write(output.join(format!("{}.json",case["id"].as_str().unwrap())),serde_json::to_vec_pretty(&json!({"caseId":case["id"],"actual":actual,"expected":case["expected"],"pass":passed})).unwrap()).unwrap();
        assert!(
            passed,
            "{} first actual retained {}",
            case["id"],
            output.display()
        );
        completed += 1;
    }
    assert_eq!(completed, 7);
}
#[test]
fn independent_strict_structure_and_own_precedence() {
    let columns = vec![("wetbulb".into(), vec![Some(5.0); 2])];
    assert!(matches!(
        weather::asof(&[0, 1], &[0, 0], &columns),
        Err(Error::ClockOrder)
    ));
    assert!(matches!(
        weather::asof(&[1, 0], &[0, 1], &columns),
        Err(Error::ClockOrder)
    ));
    assert!(matches!(
        weather::asof(&[0, 1], &[0], &columns),
        Err(Error::Shape)
    ));
    let duplicate = vec![
        ("wetbulb".into(), vec![Some(5.0)]),
        ("wetbulb".into(), vec![Some(7.0)]),
    ];
    assert!(matches!(
        weather::asof(&[0], &[0], &duplicate),
        Err(Error::DuplicateColumn)
    ));
    let values = weather::fill_owned(&[Some(5.0), None, Some(-0.0)], &[Some(7.0); 3]).unwrap();
    assert_eq!(values[0], Some(5.0));
    assert_eq!(values[1], Some(7.0));
    assert_eq!(values[2].unwrap().to_bits(), 1u64 << 63);
    assert_eq!(
        weather::fill_owned(&[Some(1.0)], &[]).unwrap_err(),
        Error::Shape
    );
}
