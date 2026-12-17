//! Independent frozen substrate cases, not expected values from this candidate.
use super::{decimal, reduction, time};
use serde_json::Value;
use sha2::{Digest, Sha256};

fn controls() -> Vec<Value> {
    let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
        .join("_generated/test-fixtures/docs/evidence/cw3-primary-substrate-20261217/_generated/controls.json");
    let body = std::fs::read(path).unwrap();
    assert_eq!(
        format!("{:x}", Sha256::digest(&body)),
        "2bddfdb8257e92fef53f110b1babfed7617cb5c129db298c858e33043413e939"
    );
    serde_json::from_slice::<Value>(&body).unwrap()["cases"]
        .as_array()
        .unwrap()
        .clone()
}

/// Decode the independently declared Python hex notation directly into bits.
/// No candidate arithmetic/rounding/reduction is used to manufacture expected.
fn fp(value: &Value) -> f64 {
    let text = value["hex"].as_str().unwrap();
    match text {
        "inf" => return f64::INFINITY,
        "-inf" => return f64::NEG_INFINITY,
        "nan" => return f64::NAN,
        _ => {}
    }
    let sign = if text.starts_with('-') { 1u64 << 63 } else { 0 };
    let (mantissa, exponent) = text
        .trim_start_matches('-')
        .strip_prefix("0x")
        .unwrap()
        .split_once('p')
        .unwrap();
    let (whole, fraction) = mantissa.split_once('.').unwrap();
    if whole == "0" && fraction == "0" {
        return f64::from_bits(sign);
    }
    assert_eq!(fraction.len(), 13);
    let fraction = u64::from_str_radix(fraction, 16).unwrap();
    let exponent: i32 = exponent.parse().unwrap();
    let encoded = if whole == "0" {
        0
    } else {
        (exponent + 1023) as u64
    };
    f64::from_bits(sign | (encoded << 52) | fraction)
}

fn exact(actual: f64, expected: &Value) {
    match expected["classification"].as_str() {
        Some("nan") => assert!(actual.is_nan()),
        Some("positive-inf") => assert_eq!(actual, f64::INFINITY),
        _ => assert_eq!(actual.to_bits(), fp(expected).to_bits()),
    }
}

#[test]
fn independent_decimal_lattice_and_note_text() {
    let mut count = 0;
    for case in controls() {
        let id = case["id"].as_str().unwrap();
        if id.starts_with("decimal-round-") || id.starts_with("round-") {
            let value = fp(&case["input"]["value"]);
            let digits = case["input"]["digits"].as_i64().unwrap() as i32;
            exact(decimal::round(value, digits).unwrap(), &case["expected"]);
            count += 1;
        } else if id.starts_with("notes-one-decimal-") {
            assert_eq!(
                decimal::one_decimal(fp(&case["input"]["value"])),
                case["expected"]["text"].as_str().unwrap()
            );
            count += 1;
        }
    }
    assert_eq!(count, 22);
}

#[test]
fn independent_reductions_and_group_reset() {
    let mut count = 0;
    for case in controls() {
        let id = case["id"].as_str().unwrap();
        if id.starts_with("pairwise-") || id == "negative-zero-reduction" {
            let values: Vec<f64> = case["input"]["values"]
                .as_array()
                .unwrap()
                .iter()
                .map(fp)
                .collect();
            exact(reduction::sum(&values), &case["expected"]["value"]);
            count += 1;
        } else if id.starts_with("group-cumsum-") {
            let mut state = reduction::Compensated::default();
            let mut previous = None;
            for ((value, label), expected) in case["input"]["values"]
                .as_array()
                .unwrap()
                .iter()
                .zip(case["input"]["labels"].as_array().unwrap())
                .zip(case["expected"]["values"].as_array().unwrap())
            {
                if previous != Some(label) {
                    state = reduction::Compensated::default();
                }
                exact(state.add(fp(value)), expected);
                previous = Some(label);
            }
            count += 1;
        }
    }
    assert_eq!(count, 6);
}

#[test]
fn independent_following_holds_nat_and_hours() {
    let cases = controls();
    let nat = cases
        .iter()
        .find(|v| v["id"] == "nat-hold-and-confirm")
        .unwrap();
    let ticks = nat["input"]["utcEpochSeconds"]
        .as_array()
        .unwrap()
        .iter()
        .map(|v| v.as_i64())
        .collect();
    let index = time::Index::Datetime {
        ticks,
        ticks_per_second: 1,
    };
    let holds = time::held_seconds(&index).unwrap().unwrap();
    for (actual, expected) in holds
        .iter()
        .zip(nat["expected"]["heldSeconds"].as_array().unwrap())
    {
        exact(*actual, expected);
    }
    assert_eq!(
        time::confirm(&index, &[true; 4], 300.0, 1.0).unwrap(),
        vec![false, false, true, true]
    );
    for id in ["hours-divide-before-sum", "range-hours-count-before-divide"] {
        let case = cases.iter().find(|v| v["id"] == id).unwrap();
        let input = &case["input"];
        let index = if let Some(values) = input["indexEpochSeconds"].as_array() {
            time::Index::Datetime {
                ticks: values.iter().map(|v| v.as_i64()).collect(),
                ticks_per_second: 1,
            }
        } else {
            time::Index::Other {
                len: input["rangeRows"].as_u64().unwrap() as usize,
            }
        };
        let flags: Vec<bool> = input["mask"]
            .as_array()
            .unwrap()
            .iter()
            .map(|v| v.as_bool().unwrap())
            .collect();
        exact(
            time::hours(&index, &flags, fp(&input["pollSeconds"])).unwrap(),
            &case["expected"]["value"],
        );
    }
}
