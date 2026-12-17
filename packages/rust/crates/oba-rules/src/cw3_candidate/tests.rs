use super::*;
use serde_json::json;
use sha2::{Digest, Sha256};
use std::{fs, path::PathBuf};
fn packet() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR"))
        .join("_generated/test-fixtures/docs/evidence/cw3-source-intake-20261216")
}
fn indexed(record: &Value) -> Value {
    let bytes = fs::read(packet().join(record["path"].as_str().unwrap())).unwrap();
    assert_eq!(
        format!("{:x}", Sha256::digest(&bytes)),
        record["sha256"].as_str().unwrap()
    );
    serde_json::from_slice(&bytes).unwrap()
}
fn ordered(value: &Value) -> Vec<Value> {
    let mut rows = value.as_array().unwrap().clone();
    rows.sort_by(|a, b| a["equipment_id"].as_str().cmp(&b["equipment_id"].as_str()));
    rows
}
fn exercise(hand: Value, oracles: Value) {
    let roles = [
        "supply_condenser_water_temperature",
        "weather_service_air_wet_bulb_temperature",
        "cooling_tower_fan_command",
        "pump_operating_status",
        "chiller_operating_status",
        "chilled_water_volume_flow_rate",
        "chilled_water_pump_command",
        "operating_status",
    ];
    for record in hand["records"].as_array().unwrap() {
        let case = indexed(record);
        let request = &case["request"];
        let oracle = oracles["records"]
            .as_array()
            .unwrap()
            .iter()
            .find(|r| r["ruleId"] == record["ruleId"] && r["id"] == record["id"])
            .unwrap();
        let expected = indexed(oracle);
        let rows = request["rows"]
            .as_array()
            .unwrap()
            .iter()
            .map(|row| {
                let source = if row["equipment_id"].is_null() {
                    None
                } else {
                    Some(row["equipment_id"].as_str().unwrap().to_owned())
                };
                Row {
                    source,
                    tick: 1_767_225_600_000_000_i128
                        + i128::from(row["seconds"].as_i64().unwrap()) * 1_000_000,
                    cells: std::array::from_fn(|i| {
                        let value = &row["values"][roles[i]];
                        if value.is_null() {
                            None
                        } else {
                            Some(value.as_f64().unwrap())
                        }
                    }),
                }
            })
            .collect::<Vec<_>>();
        let overrides = request["sourceTunerOverrides"]
            .as_object()
            .unwrap()
            .iter()
            .map(|(key, value)| (key.clone(), value.as_f64().unwrap()))
            .collect::<Vec<_>>();
        let id = record["ruleId"].as_str().unwrap();
        let actual = match evaluate(
            id,
            &rows,
            request["pollSeconds"].as_f64().unwrap(),
            &overrides,
        ) {
            Ok(rows) => json!({"rows":rows,"sqlstate":null}),
            Err(error) => {
                assert!(
                    error.sqlstate.is_some(),
                    "Unexpected owned input error: {}",
                    error.message
                );
                json!({"rows":[],"sqlstate":error.sqlstate,"message":error.message})
            }
        };
        if let Some(destination) = std::env::var_os("OBA_CW3_ACTUAL") {
            let path = PathBuf::from(destination)
                .join(id)
                .join(format!("{}.json", record["id"].as_str().unwrap()));
            fs::create_dir_all(path.parent().unwrap()).unwrap();
            fs::write(path, serde_json::to_vec_pretty(&actual).unwrap()).unwrap();
        }
        assert_eq!(
            actual["sqlstate"], expected["sqlstate"],
            "{id}/{}",
            record["id"]
        );
        assert_eq!(
            ordered(&actual["rows"]),
            ordered(&expected["rows"]),
            "{id}/{}",
            record["id"]
        );
    }
}

fn read(name: &str) -> Value {
    serde_json::from_slice(&fs::read(packet().join(name)).unwrap()).unwrap()
}
#[test]
fn complete_original_source68() {
    let hand = read("hand-index.json");
    assert_eq!(hand["records"].as_array().unwrap().len(), 68);
    exercise(hand, read("_generated/source-observations/index.json"));
}
#[test]
fn fan_overflow_source4() {
    let hand = read("supplement/fan-overflow/index.json");
    assert_eq!(hand["records"].as_array().unwrap().len(), 4);
    exercise(
        hand,
        read("supplement/fan-overflow/_generated/oracle-index.json"),
    );
}

#[test]
fn unicode_scalar_source_key() {
    let hand = read("supplement/typed-keys/index.json");
    assert_eq!(hand["records"].as_array().unwrap().len(), 1);
    exercise(
        hand,
        read("supplement/typed-keys/_generated/oracle-index.json"),
    );
}
