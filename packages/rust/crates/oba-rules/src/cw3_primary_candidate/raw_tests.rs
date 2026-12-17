//! Closed f64 scientific projection; no whole/public/coercion-equivalence claim.
use super::{
    physical::Evidence,
    raw::{self, Parameters, Rule},
    scalar::{Cell, Kind},
};
use num_traits::ToPrimitive;
use serde_json::{json, Value};
use sha2::{Digest, Sha256};
fn scalar(value: &Value) -> Option<f64> {
    match Cell::from_capture(value).unwrap().kind {
        Kind::Float(value) => (!value.is_nan()).then_some(value),
        Kind::Integer(value) => value.to_f64(),
        Kind::None | Kind::PandasNa => None,
        _ => panic!("frozen numeric input"),
    }
}
fn parameter(value: &Value) -> Option<f64> {
    match Cell::from_capture(value).unwrap().kind {
        Kind::Float(value) => Some(value),
        Kind::Integer(value) => value.to_f64(),
        _ => None,
    }
}
#[test]
fn first_typed_raw_69_original_masks_and_five_declared_differences() {
    let root = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("_generated/test-fixtures");
    let folder = root.join("docs/evidence/cw3-primary-native-private-20261217/_generated");
    let bytes = std::fs::read(folder.join("rust-raw74-stage-freeze.json")).unwrap();
    assert_eq!(
        format!("{:x}", Sha256::digest(&bytes)),
        "9fa447748e1e0100870a601912c14af5d89f4b8321dd25509d8a25b6fb940999"
    );
    let packet: Value = serde_json::from_slice(&bytes).unwrap();
    let bytes = std::fs::read(folder.join("typed-raw-membership.json")).unwrap();
    assert_eq!(
        format!("{:x}", Sha256::digest(&bytes)),
        "dca10caf464ee7c3dd38af170714cad04afea7c8c5fd77201a11afd5ebee5731"
    );
    let membership: Value = serde_json::from_slice(&bytes).unwrap();
    let out = std::env::var("OBA_CW3_TYPED_RAW_OUTPUT").unwrap_or_else(|_| {
        format!(
            "/tmp/oba-cw3-typed-raw-{}-{}",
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
    let (mut science, mut differences) = (0, 0);
    for case in packet["cases"].as_array().unwrap() {
        let id = case["caseId"].as_str().unwrap();
        if !membership["sourceComparisonCaseIds"]
            .as_array()
            .unwrap()
            .contains(&case["caseId"])
        {
            let difference = membership["declaredRepresentationDifferences"]
                .as_array()
                .unwrap()
                .iter()
                .find(|value| value["caseId"] == case["caseId"])
                .unwrap();
            std::fs::write(
                out.join(format!("{id}.json")),
                serde_json::to_vec_pretty(difference).unwrap(),
            )
            .unwrap();
            differences += 1;
            continue;
        }
        let source_rule = case["sourceRuleId"].as_str().unwrap();
        let rule = Rule::from_source_id(source_rule).unwrap();
        let mut params = Parameters::default();
        let get = |name| {
            parameter(
                &case["effectiveStageInputParameters"]["entries"]
                    .as_array()
                    .unwrap()
                    .iter()
                    .find(|pair| pair[0] == name)
                    .unwrap()[1],
            )
            .unwrap()
        };
        match rule {
            Rule::Approach => params.approach_max = get("approach_max"),
            Rule::FanExcess => {
                params.cw_approach = get("cw_approach");
                params.excess_beyond_approach = get("excess_beyond_approach");
            }
            Rule::Optimization => {
                params.cw_approach = get("cw_approach");
                params.cw_slack = get("cw_slack");
            }
        }
        let mut columns = Vec::new();
        for column in case["frame"]["columns"].as_array().unwrap() {
            if membership["measurementRoleNames"]
                .as_array()
                .unwrap()
                .contains(&column["label"])
            {
                columns.push((
                    column["label"].as_str().unwrap().to_owned(),
                    column["series"]["values"]
                        .as_array()
                        .unwrap()
                        .iter()
                        .map(scalar)
                        .collect(),
                ));
            }
        }
        let input = Evidence {
            rows: case["frame"]["index"]["values"].as_array().unwrap().len(),
            columns,
        };
        let actual = raw::evaluate(rule, &input, &params);
        let target = case["expectedOriginalCompute"]["value"]["values"]
            .as_array()
            .unwrap()
            .iter()
            .map(|value| match Cell::from_capture(value).unwrap().kind {
                Kind::Boolean(value) => value,
                _ => panic!("original Boolean raw scientific output"),
            })
            .collect::<Vec<_>>();
        let passed = actual == target;
        std::fs::write(out.join(format!("{id}.json")),serde_json::to_vec_pretty(&json!({"caseId":id,"actual":actual,"expectedOriginalRawMask":target,"pass":passed,"scope":"numeric raw scientific component; not dataframe wrappers or whole request"})).unwrap()).unwrap();
        assert!(passed, "{id} first actual retained {}", out.display());
        science += 1;
    }
    assert_eq!((science, differences), (69, 5));
}
#[test]
fn independent_finite_overflow_and_source_fan_priority() {
    let evidence = |water, wet, fan| Evidence {
        rows: 1,
        columns: vec![
            (
                "supply_condenser_water_temperature".into(),
                vec![Some(water)],
            ),
            (
                "weather_service_air_wet_bulb_temperature".into(),
                vec![Some(wet)],
            ),
            ("cooling_tower_fan_command".into(), vec![Some(fan)]),
        ],
    };
    let params = Parameters::default();
    let input = evidence(f64::MAX, -f64::MAX, 1.0);
    assert_eq!(raw::evaluate(Rule::Approach, &input, &params), vec![true]);
    let params = Parameters {
        cw_approach: f64::MAX,
        excess_beyond_approach: f64::MAX,
        cw_slack: f64::MAX,
        ..Parameters::default()
    };
    assert_eq!(raw::evaluate(Rule::FanExcess, &input, &params), vec![false]);
    assert_eq!(
        raw::evaluate(
            Rule::Optimization,
            &evidence(f64::MAX, f64::MAX, 1.0),
            &params
        ),
        vec![true]
    );
    let params = Parameters::default();
    assert_eq!(
        raw::evaluate(Rule::Approach, &evidence(15.0, 5.0, 0.5), &params),
        vec![false]
    );
    assert_eq!(
        raw::evaluate(
            Rule::Approach,
            &evidence(15.0, 5.0, f64::from_bits(0.5f64.to_bits() + 1)),
            &params
        ),
        vec![true]
    );
    let mut input = evidence(15.0, 5.0, 0.0);
    input
        .columns
        .push(("supply_fan_command".into(), vec![Some(1.0)]));
    assert_eq!(raw::evaluate(Rule::Approach, &input, &params), vec![false]);
    input.columns[2].1[0] = None;
    assert_eq!(raw::evaluate(Rule::Approach, &input, &params), vec![true]);
}
