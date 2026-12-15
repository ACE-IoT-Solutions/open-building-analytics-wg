//! Distinct six-screen transport, retaining exact UTC tokens until native parsing.
use js_sys::{Array, Float64Array, Object, Reflect};
use oba_rules::screening_profile::{self, ScreeningError, ScreeningInput, ScreeningTimestamp};
use serde_json::Value;
use wasm_bindgen::prelude::*;

fn failure(error: ScreeningError) -> JsValue {
    super::error(error.envelope())
}
fn decode_error(code: &str, path: &str, message: &str) -> JsValue {
    failure(ScreeningError {
        code: code.into(),
        path: path.into(),
        message: message.into(),
        source_sql_state: None,
    })
}
fn plain(value: &JsValue) -> bool {
    if !value.is_object() || Array::is_array(value) {
        return false;
    }
    let prototype = Object::get_prototype_of(&Object::from(value.clone()));
    prototype.is_null() || Object::is(&prototype, &Object::get_prototype_of(&Object::new()))
}
fn scalar(value: JsValue) -> Value {
    if let Some(value) = value.as_string() {
        Value::String(value)
    } else if let Some(value) = value.as_bool() {
        Value::Bool(value)
    } else if let Some(value) = value.as_f64() {
        serde_json::Number::from_f64(value)
            .map(Value::Number)
            .unwrap_or(Value::Null)
    } else {
        Value::Null
    }
}
fn decode(value: JsValue, binding: bool) -> Result<Value, JsValue> {
    let (code, path) = if binding {
        ("invalid_binding", "/screeningBinding")
    } else {
        ("invalid_parameter", "/params")
    };
    if value.is_null() || value.is_undefined() {
        return Ok(Value::Null);
    }
    if !plain(&value) {
        return Err(decode_error(code, path, "Expected a plain JSON object"));
    }
    // Detect cycles before traversing fields, without dropping undefined keys or nonfinite cells.
    js_sys::JSON::stringify(&value)
        .map_err(|_| decode_error(code, path, "Cyclic or unsupported JSON object"))?;
    let object = Object::from(value);
    let mut fields = serde_json::Map::new();
    for key in Object::keys(&object).iter() {
        let name = key.as_string().expect("Object key");
        let value = Reflect::get(&object, &key)
            .map_err(|_| decode_error(code, path, "Cannot read JSON field"))?;
        let decoded = if binding && name == "sourceRoleColumns" && plain(&value) {
            let mapping = Object::from(value);
            let mut columns = serde_json::Map::new();
            for role in Object::keys(&mapping).iter() {
                columns.insert(
                    role.as_string().expect("Object key"),
                    scalar(
                        Reflect::get(&mapping, &role)
                            .map_err(|_| decode_error(code, path, "Cannot read role binding"))?,
                    ),
                );
            }
            Value::Object(columns)
        } else {
            scalar(value)
        };
        fields.insert(name, decoded);
    }
    Ok(Value::Object(fields))
}

fn configuration(
    id: &str,
    params: JsValue,
    screening_binding: JsValue,
    foreign_apar_binding: JsValue,
) -> Result<(Value, Value), JsValue> {
    oba_rules::require_native(id).map_err(super::error)?;
    let params = decode(params, false)?;
    screening_profile::preflight_parameters(id, Some(&params)).map_err(failure)?;
    if !foreign_apar_binding.is_null() && !foreign_apar_binding.is_undefined() {
        return Err(decode_error(
            "invalid_binding",
            "/apar_binding",
            "APAR binding is not valid for a screening profile",
        ));
    }
    let binding = decode(screening_binding, true)?;
    screening_profile::preflight_configuration(id, Some(&params), &binding).map_err(failure)?;
    Ok((params, binding))
}
/// Validate actual current screen configuration before local CSV mapping/clock conversion.
#[wasm_bindgen]
pub fn preflight_screening(
    id: &str,
    params: JsValue,
    screening_binding: JsValue,
) -> Result<(), JsValue> {
    configuration(id, params, screening_binding, JsValue::UNDEFINED).map(|_| ())
}

/// Explicit-binding six-screen entry point. Availability and native configuration come first.
// Keep typed arrays, exact UTC text and the two distinct binding slots explicit at the ABI.
#[allow(clippy::too_many_arguments)]
#[wasm_bindgen]
pub fn run_screening(
    id: &str,
    timestamps: &Float64Array,
    columns: &Object,
    params: JsValue,
    screening_binding: JsValue,
    equipment_ids: JsValue,
    timestamps_utc: JsValue,
    foreign_apar_binding: JsValue,
) -> Result<JsValue, JsValue> {
    let (params, binding) = configuration(id, params, screening_binding, foreign_apar_binding)?;
    let values = super::checked_timestamps(timestamps)?;
    let times = if timestamps_utc.is_null() || timestamps_utc.is_undefined() {
        values
            .into_iter()
            .map(ScreeningTimestamp::Seconds)
            .collect()
    } else {
        let tokens: Vec<String> = serde_wasm_bindgen::from_value(timestamps_utc).map_err(|_| {
            decode_error(
                "invalid_timestamp",
                "/timestampsUtc",
                "Expected an exact UTC string array",
            )
        })?;
        tokens.into_iter().map(ScreeningTimestamp::Utc).collect()
    };
    let mut input = ScreeningInput {
        timestamps: times,
        columns: Default::default(),
    };
    if !plain(columns.as_ref()) {
        return Err(decode_error(
            "invalid_input",
            "/columns",
            "Expected typed role-column object",
        ));
    }
    for key in Object::keys(columns).iter() {
        let name = key.as_string().expect("Object key");
        if name == "equipment_id" {
            return Err(decode_error(
                "invalid_input",
                "/columns/equipment_id",
                "Use equipment_ids for exact string labels, not a numeric role column",
            ));
        }
        let values = Reflect::get(columns, &key)?
            .dyn_into::<Float64Array>()
            .map_err(|_| {
                decode_error(
                    "invalid_input",
                    &format!("/columns/{}", name.replace('~', "~0").replace('/', "~1")),
                    "Every role column must be Float64Array",
                )
            })?;
        input.columns.insert(
            name,
            values
                .to_vec()
                .into_iter()
                .map(|value| {
                    serde_json::Number::from_f64(value)
                        .map(Value::Number)
                        .unwrap_or(Value::Null)
                })
                .collect(),
        );
    }
    if !equipment_ids.is_null() && !equipment_ids.is_undefined() {
        let labels: Vec<String> = serde_wasm_bindgen::from_value(equipment_ids).map_err(|_| {
            decode_error(
                "invalid_input",
                "/columns/equipment_id",
                "Equipment labels must remain strings",
            )
        })?;
        input.columns.insert(
            "equipment_id".into(),
            labels.into_iter().map(Value::String).collect(),
        );
    }
    super::encode_output(
        screening_profile::evaluate_for_plot(id, &input, Some(&params), &binding)
            .map_err(failure)?,
    )
}
