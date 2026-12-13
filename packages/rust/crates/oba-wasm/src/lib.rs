//! Typed-array browser bindings for native educational rule kernels.
#![deny(missing_docs)]
#![forbid(unsafe_code)]
use js_sys::{Float64Array, Int8Array, Object, Reflect};
use oba_rules::{Inputs, Params};
use serde::Serialize;
use wasm_bindgen::prelude::*;

fn error(value: impl ToString) -> JsValue {
    JsValue::from_str(&value.to_string())
}
/// List compiled rule-card metadata.
#[wasm_bindgen]
pub fn list_rules() -> Result<JsValue, JsValue> {
    oba_rules::metadata()
        .serialize(&serde_wasm_bindgen::Serializer::json_compatible())
        .map_err(error)
}
/// Read one compiled rule card.
#[wasm_bindgen]
pub fn describe(id: &str) -> Result<JsValue, JsValue> {
    let card = oba_rules::metadata()
        .into_iter()
        .find(|c| c["id"] == id)
        .ok_or_else(|| error(format!("Unknown rule: {id}")))?;
    card.serialize(&serde_wasm_bindgen::Serializer::json_compatible())
        .map_err(error)
}
/// Run one rule with SI typed-array columns. NaN inputs represent missing observations.
/// Outputs use Int8Array codes -1 unknown, 0 false, 1 true and a JSON-compatible summary.
#[wasm_bindgen]
pub fn run(
    id: &str,
    timestamps: &Float64Array,
    columns: &Object,
    params: JsValue,
) -> Result<JsValue, JsValue> {
    let mut input = Inputs {
        timestamps: timestamps.to_vec(),
        columns: Default::default(),
    };
    for key in Object::keys(columns).iter() {
        let name = key
            .as_string()
            .ok_or_else(|| error("Column name must be a string"))?;
        let value = Reflect::get(columns, &key)?;
        if !value.is_instance_of::<Float64Array>() {
            return Err(error("Every role column must be Float64Array"));
        }
        let values = Float64Array::new(&value)
            .to_vec()
            .into_iter()
            .map(|x| x.is_finite().then_some(x))
            .collect();
        input.columns.insert(name, values);
    }
    let params: Params = if params.is_null() || params.is_undefined() {
        Params::new()
    } else {
        serde_wasm_bindgen::from_value(params).map_err(error)?
    };
    let output = oba_rules::evaluate(id, &input, &params).map_err(error)?;
    let encode = |values: Vec<Option<bool>>| {
        let values: Vec<i8> = values
            .into_iter()
            .map(|v| match v {
                None => -1,
                Some(false) => 0,
                Some(true) => 1,
            })
            .collect();
        Int8Array::from(values.as_slice())
    };
    let result = Object::new();
    let timeline = Object::new();
    Reflect::set(
        &timeline,
        &"timestamps".into(),
        &Float64Array::from(output.timeline.timestamps.as_slice()),
    )?;
    Reflect::set(&timeline, &"raw".into(), &encode(output.timeline.raw))?;
    Reflect::set(
        &timeline,
        &"confirmed".into(),
        &encode(output.timeline.confirmed),
    )?;
    Reflect::set(&result, &"timeline".into(), &timeline)?;

    let diagnostics = Object::new();
    for (name, values) in &output.diagnostics {
        let values: Vec<f64> = values.iter().map(|v| v.unwrap_or(f64::NAN)).collect();
        Reflect::set(
            &diagnostics,
            &name.as_str().into(),
            &Float64Array::from(values.as_slice()),
        )?;
    }
    Reflect::set(&result, &"diagnostics".into(), &diagnostics)?;
    Reflect::set(&result, &"raw".into(), &encode(output.raw))?;
    Reflect::set(&result, &"confirmed".into(), &encode(output.confirmed))?;
    let serializer = serde_wasm_bindgen::Serializer::json_compatible();
    Reflect::set(
        &result,
        &"summary".into(),
        &output.summary.serialize(&serializer).map_err(error)?,
    )?;
    Ok(result.into())
}
