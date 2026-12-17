//! First raw-stage comparison against byte-pinned original input/results.
//! Original effective parameters are stage INPUTS: this is not a whole evaluator.
use super::{
    frame::Frame,
    predicates::{self, Error},
    scalar::Cell,
};
use serde_json::{json, Value};
use sha2::{Digest, Sha256};

fn capture_error(error: Error) -> Value {
    match error {
        Error::RawTextArithmetic => {
            json!({"kind":"exception","class":"TypeError","module":"builtins",
            "message":"can only concatenate str (not \"float\") to str"})
        }
        Error::Numeric(error) => json!({"developmentGap":"numeric", "detail":format!("{error:?}")}),
        Error::Arithmetic(error) => {
            json!({"developmentGap":"arithmetic", "detail":format!("{error:?}")})
        }
        Error::Parameter(error) => {
            json!({"developmentGap":"parameter", "detail":format!("{error:?}")})
        }
        other => json!({"developmentGap":format!("{other:?}")}),
    }
}

#[test]
fn first_raw_74_complete_series_or_original_exception() {
    let root = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("_generated/test-fixtures");
    let path = root.join(
        "docs/evidence/cw3-primary-native-private-20261217/_generated/rust-raw74-stage-freeze.json",
    );
    let body = std::fs::read(path).unwrap();
    assert_eq!(
        format!("{:x}", Sha256::digest(&body)),
        "9fa447748e1e0100870a601912c14af5d89f4b8321dd25509d8a25b6fb940999"
    );
    let packet: Value = serde_json::from_slice(&body).unwrap();
    let out = std::path::PathBuf::from(std::env::var("OBA_CW3_RAW_STAGE_OUTPUT").unwrap_or_else(
        |_| {
            std::env::temp_dir()
                .join(format!(
                    "oba-cw3-raw-stage-{}-{}",
                    std::process::id(),
                    std::time::SystemTime::now()
                        .duration_since(std::time::UNIX_EPOCH)
                        .unwrap()
                        .as_nanos()
                ))
                .to_string_lossy()
                .into_owned()
        },
    ));
    assert!(!out.exists(), "Never overwrite an actual first attempt");
    std::fs::create_dir_all(&out).unwrap();
    let mut completed = 0;
    for case in packet["cases"].as_array().unwrap() {
        let frame = Frame::from_capture(&case["frame"], &case["rawClock"]).unwrap();
        let parameters = case["effectiveStageInputParameters"]["entries"]
            .as_array()
            .unwrap()
            .iter()
            .map(|pair| {
                (
                    pair[0].as_str().unwrap().to_owned(),
                    Cell::from_capture(&pair[1]).unwrap(),
                )
            })
            .collect::<Vec<_>>();
        let actual = match predicates::raw(
            case["sourceRuleId"].as_str().unwrap(),
            &frame,
            &parameters,
        ) {
            Ok(mask) => {
                let values = mask
                    .values
                    .into_iter()
                    .map(|value| match value {
                        None => json!({"type":"NAType","value":"<NA>"}),
                        Some(value) if mask.nullable => json!({"type":"bool","value":value}),
                        Some(value) => json!(value),
                    })
                    .collect::<Vec<_>>();
                json!({"kind":"return","value":{"type":"Series","dtype":if mask.nullable {"boolean"} else {"bool"},
                    "name":{"type":"NoneType","value":null},"index":frame.index,"values":values}})
            }
            Err(error) => capture_error(error),
        };
        let mut target = case["expectedOriginalCompute"].clone();
        let warnings = target.as_object_mut().unwrap().remove("warnings");
        assert!(warnings.is_none_or(|warnings| warnings.as_array().unwrap().is_empty()));
        let passed = actual == target;
        let record = json!({"caseId":case["caseId"],"actual":actual,"expected":target,"pass":passed,
            "scope":"raw predicate only, original effective parameters INPUTS"});
        std::fs::write(
            out.join(format!("{}.json", case["caseId"].as_str().unwrap())),
            serde_json::to_vec_pretty(&record).unwrap(),
        )
        .unwrap();
        assert!(
            passed,
            "{}; first actual retained in {}",
            case["caseId"],
            out.display()
        );
        completed += 1;
    }
    assert_eq!(completed, 74);
    std::fs::write(out.join("receipt.json"),serde_json::to_vec_pretty(&json!({"cases":completed,"scope":"73 full raw Series +1 original raw exception, no whole/effective-parameter/weather/proof/summary qualification","sourceCalls":0})).unwrap()).unwrap();
}
