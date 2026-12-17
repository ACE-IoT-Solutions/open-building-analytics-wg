//! Mechanics/raw-value ownership tests; no source rules or expected detector calls.
use super::{
    float_repr,
    frame::Frame,
    scalar::{Cell, Kind},
};
use serde_json::{json, Value};
use sha2::{Digest, Sha256};

fn source_float_cells(value: &Value, visit: &mut impl FnMut(&Value)) {
    if value.is_object()
        && value.get("hex").and_then(Value::as_str).is_some()
        && value.get("decimal").and_then(Value::as_str).is_some()
    {
        visit(value);
    }
    match value {
        Value::Object(fields) => {
            for child in fields.values() {
                source_float_cells(child, visit);
            }
        }
        Value::Array(values) => {
            for child in values {
                source_float_cells(child, visit);
            }
        }
        _ => {}
    }
}

#[test]
fn exact_frozen_input_and_hand_output_float_representations() {
    let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR"))
        .join("_generated/test-fixtures/docs/evidence/cw3-primary-substrate-20261217/_generated/controls.json");
    let raw = std::fs::read(path).unwrap();
    assert_eq!(
        format!("{:x}", Sha256::digest(&raw)),
        "2bddfdb8257e92fef53f110b1babfed7617cb5c129db298c858e33043413e939"
    );
    let data: Value = serde_json::from_slice(&raw).unwrap();
    let mut checked = 0;
    source_float_cells(&data, &mut |descriptor| {
        let tagged = json!({"type":"float", "hex":descriptor["hex"]});
        let input = Cell::from_capture(&tagged).unwrap();
        let Kind::Float(value) = input.kind else {
            panic!("Expected float carrier");
        };
        assert_eq!(
            float_repr::hexadecimal(value),
            descriptor["hex"].as_str().unwrap()
        );
        assert_eq!(
            float_repr::decimal(value),
            descriptor["decimal"].as_str().unwrap()
        );
        let output = float_repr::captured(value);
        assert_eq!(output["hex"], descriptor["hex"]);
        assert_eq!(output["decimal"], descriptor["decimal"]);
        checked += 1;
    });
    assert!(checked > 150);
}

fn input_frame() -> (Value, Value) {
    let index = json!({"type":"RangeIndex", "dtype":"int64", "name":{"type":"NoneType","value":null}, "values":[0,1,2]});
    let series = json!({"type":"Series", "dtype":"object", "name":"water", "index":index,
                       "values":[{"type":"float","hex":"-0x0.0p+0","decimal":"-0.0","finite":true},
                                 "bad", {"type":"NAType","value":null}]});
    (
        json!({"type":"DataFrame","index":index,
           "columns":[{"label":"water","series":series.clone()}, {"label":"water","series":series}],
           "attrs":{"type":"dict","entries":[["equipment_id","α"]]}}),
        json!({"kind":"other"}),
    )
}

#[test]
fn complete_owned_columns_duplicate_labels_and_scalar_kinds() {
    let (source, clock) = input_frame();
    let frame = Frame::from_capture(&source, &clock).unwrap();
    assert_eq!(frame.index, source["index"]);
    assert!(matches!(frame.clock, super::time::Index::Other { len: 3 }));
    assert_eq!(frame.columns.len(), 2);
    assert_eq!(frame.attributes, vec![(json!("equipment_id"), json!("α"))]);
    let columns = frame.named("water");
    assert_eq!(columns.len(), 2);
    assert_eq!(columns[0].name, json!("water"));
    assert_eq!(columns[0].dtype, "object");
    assert_eq!(columns[0].index, source["index"]);
    assert!(
        matches!(columns[0].values[0].kind, Kind::Float(value) if value.to_bits()==(-0.0f64).to_bits())
    );
    assert_eq!(
        columns[0].values[0].original,
        source["columns"][0]["series"]["values"][0]
    );
    assert!(matches!(&columns[0].values[1].kind, Kind::Text(text) if text=="bad"));
    assert!(columns[0].values[2].missing());
    for raw in [
        json!(true),
        json!(17),
        json!({"type":"NoneType","value":null}),
        json!({"type":"NaTType","value":null}),
    ] {
        let cell = Cell::from_capture(&raw).unwrap();
        match cell.kind {
            Kind::Boolean(value) => assert!(value),
            Kind::Integer(value) => assert_eq!(value.to_string(), "17"),
            Kind::None | Kind::Nat => assert!(cell.missing()),
            _ => panic!("Unexpected fixture scalar"),
        }
    }
    let raw = json!({"type":"dict","entries":[["$serde_json::private::Number","15"]]});
    let cell = Cell::from_capture(&raw).unwrap();
    assert!(matches!(cell.kind, Kind::Other(value) if value==raw));
}

#[test]
fn malformed_lab_structure_is_fixture_error_not_source_refusal() {
    let (mut source, _) = input_frame();
    source["index"] = json!({"type":"DatetimeIndex","dtype":"datetime64[us, UTC]",
        "name":"timestamp_utc","values":[
            {"type":"Timestamp","iso":"1970-01-01T00:00:00+00:00","unit":"us"},
            {"type":"NaTType","value":null},
            {"type":"Timestamp","iso":"1970-01-01T00:00:02+00:00","unit":"us"}]});
    let source_index = source["index"].clone();
    for column in source["columns"].as_array_mut().unwrap() {
        column["series"]["index"] = source_index.clone();
    }
    let mut clock =
        json!({"kind":"datetime", "ticksPerSecond":1_000_000, "ticks":[0,null,2_000_000]});
    let frame = Frame::from_capture(&source, &clock).unwrap();
    let super::time::Index::Datetime {
        ticks,
        ticks_per_second,
    } = frame.clock
    else {
        panic!("datetime");
    };
    assert_eq!(ticks, vec![Some(0), None, Some(2_000_000)]);
    assert_eq!(ticks_per_second, 1_000_000);
    clock["ticks"] = json!([0]);
    assert_eq!(
        Frame::from_capture(&source, &clock).err().unwrap().0,
        "Clock/frame length"
    );
    source["columns"][0]["series"]["values"] = json!([true]);
    assert_eq!(
        Frame::from_capture(&source, &json!({"kind":"other"}))
            .err()
            .unwrap()
            .0,
        "Column/frame length"
    );
}
