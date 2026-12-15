//! Browser transport for explicitly bound APAR batches.
use js_sys::{Float64Array, Object, Reflect};
use serde_json::Value;
use wasm_bindgen::prelude::*;

/// Project a complete ordered UTC-text APAR clock without manufacturing cadence.
#[wasm_bindgen]
pub fn apar_utc_seconds(values: JsValue) -> Result<Float64Array, JsValue> {
    let tokens: Vec<String> = serde_wasm_bindgen::from_value(values).map_err(super::error)?;
    let input = oba_rules::apar::transport::from_utc_tokens(&tokens, Default::default())
        .map_err(super::error)?;
    let values: Vec<f64> = input
        .timestamps
        .iter()
        .map(|value| value.as_f64().unwrap())
        .collect();
    Ok(Float64Array::from(values.as_slice()))
}

/// Immutable native input snapshot; each run still evaluates current parameters and binding.
#[wasm_bindgen]
pub struct AparBatch {
    input: oba_rules::apar::PreparedAparInput,
}

#[wasm_bindgen]
impl AparBatch {
    /// Decode typed columns once after checking the selected native rule's availability.
    #[wasm_bindgen(constructor)]
    pub fn new(
        id: &str,
        timestamps: &Float64Array,
        columns: &Object,
        equipment_ids: JsValue,
    ) -> Result<AparBatch, JsValue> {
        oba_rules::require_native(id).map_err(super::error)?;
        Ok(Self {
            input: oba_rules::apar::PreparedAparInput::new(read_input(
                timestamps,
                columns,
                equipment_ids,
            )?),
        })
    }

    /// Evaluate the snapshot with fresh parameters and explicit qualified context.
    pub fn run(
        &self,
        id: &str,
        params: JsValue,
        apar_binding: JsValue,
    ) -> Result<JsValue, JsValue> {
        oba_rules::require_native(id).map_err(super::error)?;
        let params = if params.is_null() || params.is_undefined() {
            Default::default()
        } else {
            serde_wasm_bindgen::from_value(params).map_err(super::error)?
        };
        let binding: Value = serde_wasm_bindgen::from_value(apar_binding).map_err(super::error)?;
        super::apar_output::encode(
            self.input
                .evaluate(id, &params, &binding)
                .map_err(super::error)?,
        )
    }
}

/// Run a native APAR batch with SI numeric columns and qualified context binding.
/// Reserved equipment labels travel as an exact separate string array.
#[wasm_bindgen]
pub fn run_apar(
    id: &str,
    timestamps: &Float64Array,
    columns: &Object,
    params: JsValue,
    apar_binding: JsValue,
    equipment_ids: JsValue,
) -> Result<JsValue, JsValue> {
    AparBatch::new(id, timestamps, columns, equipment_ids)?.run(id, params, apar_binding)
}

fn read_input(
    timestamps: &Float64Array,
    columns: &Object,
    equipment_ids: JsValue,
) -> Result<oba_rules::apar::AparInput, JsValue> {
    let mut input = oba_rules::apar::AparInput {
        timestamps: super::checked_timestamps(timestamps)?
            .into_iter()
            .map(Value::from)
            .collect(),
        columns: Default::default(),
    };
    for key in Object::keys(columns).iter() {
        let name = key
            .as_string()
            .ok_or_else(|| super::error("Column name must be a string"))?;
        if name == "equipment_id" {
            return Err(super::error(
                "equipment_id must use exact equipmentIds strings",
            ));
        }
        let values = Reflect::get(columns, &key)?
            .dyn_into::<Float64Array>()
            .map_err(|_| super::error("Every numeric role column must be Float64Array"))?
            .to_vec();
        input.columns.insert(
            name,
            values
                .into_iter()
                .map(|v| {
                    if v.is_finite() {
                        Value::from(v)
                    } else {
                        Value::Null
                    }
                })
                .collect(),
        );
    }
    if !equipment_ids.is_null() && !equipment_ids.is_undefined() {
        let labels: Vec<String> =
            serde_wasm_bindgen::from_value(equipment_ids).map_err(super::error)?;
        input.columns.insert(
            "equipment_id".into(),
            labels.into_iter().map(Value::String).collect(),
        );
    }
    Ok(input)
}
