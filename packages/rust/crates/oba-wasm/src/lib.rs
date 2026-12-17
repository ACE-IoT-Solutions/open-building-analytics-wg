//! Typed-array browser bindings for native educational rule kernels.
#![deny(missing_docs)]
#![forbid(unsafe_code)]
mod aircx;
mod apar;
mod apar_output;
mod chilled_water;
pub use chilled_water::{preflight_chilled_water, run_chilled_water};
mod reset_trim;
pub use reset_trim::{run_reset_trim, ResetTrimBatch};
mod economizer;
mod js_transport;
mod minimum_oa;
pub use aircx::{preflight_aircx, preflight_aircx_configuration, run_aircx};
pub use economizer::{preflight_economizer, run_economizer, EconomizerBatch};
pub use minimum_oa::{preflight_minimum_oa, run_minimum_oa};
mod unitary_fcu;
pub use unitary_fcu::{
    evaluate_unitary_fcu_owned, preflight_unitary_fcu, run_unitary_fcu, UnitaryFcuResult,
};
mod schedule_runtime;
pub use schedule_runtime::{preflight_schedule_runtime, run_schedule_runtime};
mod screening;
mod vpacc;
pub use apar::{apar_utc_seconds, run_apar, AparBatch};
use js_sys::{Float64Array, Int8Array, Object, Reflect};
use oba_rules::{Inputs, Params};
pub use screening::{preflight_screening, run_screening};
use serde::Serialize;
pub use vpacc::run_vpacc;
use wasm_bindgen::prelude::*;

fn error(value: impl ToString) -> JsValue {
    JsValue::from_str(&value.to_string())
}
fn reject_aggregate_route(id: &str) -> Result<(), JsValue> {
    if id == oba_rules::chilled_water::RULE {
        return Err(error(
            "batch_only: use run_chilled_water for the separate exact aggregate profile",
        ));
    }
    if id == oba_rules::minimum_oa::RULE {
        return Err(error(
            "batch_only: use run_minimum_oa for the separate exact aggregate profile",
        ));
    }
    Ok(())
}
fn checked_timestamps(values: &Float64Array) -> Result<Vec<f64>, JsValue> {
    let raw: &JsValue = values.as_ref();
    if !raw.is_instance_of::<Float64Array>() {
        return Err(error("invalid_input: /timestamps must be Float64Array"));
    }
    Ok(values.to_vec())
}
/// List compiled rule-card metadata.
#[wasm_bindgen]
pub fn list_rules() -> Result<JsValue, JsValue> {
    js_sys::JSON::parse(&serde_json::to_string(&oba_rules::metadata()).map_err(error)?)
}
/// Read one compiled rule card.
#[wasm_bindgen]
pub fn describe(id: &str) -> Result<JsValue, JsValue> {
    let card = oba_rules::describe(id).map_err(error)?;
    js_sys::JSON::parse(&serde_json::to_string(&card).map_err(error)?)
}
/// Check native availability before decoding browser request fields.
#[wasm_bindgen]
pub fn ensure_native(id: &str) -> Result<(), JsValue> {
    oba_rules::require_native(id).map_err(error)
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
    oba_rules::unitary_fcu::reject_generic(id).map_err(error)?;
    oba_rules::reset_trim::reject_generic(id).map_err(error)?;
    oba_rules::require_native(id).map_err(error)?;
    reject_aggregate_route(id)?;
    oba_rules::vpacc::reject_generic(id).map_err(error)?;
    oba_rules::economizer_screening::reject_generic(id).map_err(error)?;
    if id.starts_with("aircx.") {
        return Err(error(
            "batch_only: use run_aircx with explicit aircx_binding and exact completed-window JSON",
        ));
    }
    if oba_rules::describe(id).map_err(error)?["pipeline"]
        .get("sourceScreening")
        .is_some()
    {
        return Err(error(
            "invalid_binding at /screeningBinding: use run_screening with explicit binding",
        ));
    }
    let mut input = Inputs {
        timestamps: checked_timestamps(timestamps)?,
        columns: Default::default(),
    };
    for key in Object::keys(columns).iter() {
        let name = key
            .as_string()
            .ok_or_else(|| error("Column name must be a string"))?;
        let value = Reflect::get(columns, &key)?;
        let values = value
            .dyn_into::<Float64Array>()
            .map_err(|_| error("Every role column must be Float64Array"))?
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
    encode_output(output)
}

fn encode_output(output: oba_rules::RuleOutput) -> Result<JsValue, JsValue> {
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
    if let Some(profile) = output.profile_id {
        Reflect::set(&result, &"profileId".into(), &JsValue::from_str(&profile))?;
    }
    for (key, value) in [
        ("sourceSummary", output.source_summary),
        ("sourceExecution", output.source_execution),
    ] {
        if let Some(value) = value {
            Reflect::set(
                &result,
                &key.into(),
                &js_sys::JSON::parse(&serde_json::to_string(&value).map_err(error)?)?,
            )?;
        }
    }
    Ok(result.into())
}

/// Strict UTC text to correctly rounded unique f64 clock coordinates, before any JS date parsing.
#[wasm_bindgen]
pub fn source_utc_seconds(values: JsValue) -> Result<Float64Array, JsValue> {
    let tokens: Vec<String> = serde_wasm_bindgen::from_value(values).map_err(error)?;
    let coordinates = tokens
        .iter()
        .map(|text| oba_rules::source_profile::utc_f64(text))
        .collect::<Result<Vec<_>, _>>()
        .map_err(error)?;
    Ok(Float64Array::from(coordinates.as_slice()))
}

/// Source-only typed-array batch transport retaining optional equipment labels as strings.
/// Native Source shape/identity guards run before any predicate; canonical ABI is unchanged.
#[wasm_bindgen]
pub fn run_source(
    id: &str,
    timestamps: &Float64Array,
    columns: &Object,
    params: JsValue,
    equipment_ids: JsValue,
) -> Result<JsValue, JsValue> {
    oba_rules::unitary_fcu::reject_generic(id).map_err(error)?;
    oba_rules::reset_trim::reject_generic(id).map_err(error)?;
    oba_rules::require_native(id).map_err(error)?;
    reject_aggregate_route(id)?;
    oba_rules::vpacc::reject_generic(id).map_err(error)?;
    oba_rules::economizer_screening::reject_generic(id).map_err(error)?;
    if oba_rules::describe(id).map_err(error)?["pipeline"]
        .get("sourceScreening")
        .is_some()
    {
        return Err(error(
            "invalid_binding at /screeningBinding: use run_screening with explicit binding",
        ));
    }
    use oba_rules::source_profile::{SourceInput, SourceTimestamp};
    let mut input = SourceInput {
        timestamps: checked_timestamps(timestamps)?
            .into_iter()
            .map(SourceTimestamp::Seconds)
            .collect(),
        columns: Default::default(),
    };
    for key in Object::keys(columns).iter() {
        let name = key
            .as_string()
            .ok_or_else(|| error("Column name must be a string"))?;
        let values = Reflect::get(columns, &key)?
            .dyn_into::<Float64Array>()
            .map_err(|_| error("Every role column must be Float64Array"))?
            .to_vec();
        input.columns.insert(
            name,
            values
                .into_iter()
                .map(|value| {
                    if value.is_finite() {
                        serde_json::json!(value)
                    } else {
                        serde_json::Value::Null
                    }
                })
                .collect(),
        );
    }
    if !equipment_ids.is_null() && !equipment_ids.is_undefined() {
        let labels: Vec<String> = serde_wasm_bindgen::from_value(equipment_ids).map_err(error)?;
        input.columns.insert(
            "equipment_id".into(),
            labels.into_iter().map(serde_json::Value::String).collect(),
        );
    }
    let params: Params = if params.is_null() || params.is_undefined() {
        Params::new()
    } else {
        serde_wasm_bindgen::from_value(params).map_err(error)?
    };
    let params = serde_json::to_value(params).map_err(error)?;
    encode_output(
        oba_rules::source_profile::evaluate_source_input(id, &input, Some(&params))
            .map_err(error)?,
    )
}

mod unitary_szvav;
pub use unitary_szvav::{
    evaluate_unitary_szvav_owned, preflight_unitary_szvav, run_unitary_szvav, UnitarySzvavResult,
};
