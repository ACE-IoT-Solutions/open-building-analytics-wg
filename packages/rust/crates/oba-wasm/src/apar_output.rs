//! APAR transport owns two output buffers, with disjoint views for every series.
use js_sys::{Float64Array, Int8Array, Object, Reflect};
use serde::Serialize;
use wasm_bindgen::prelude::*;

fn end(start: u32, length: usize) -> Result<u32, JsValue> {
    u32::try_from(length)
        .ok()
        .and_then(|length| start.checked_add(length))
        .ok_or_else(|| super::error("APAR output exceeds typed-array coordinates"))
}

pub(super) fn encode(output: oba_rules::RuleOutput) -> Result<JsValue, JsValue> {
    // Copy values exactly once into owned JS storage. No view references WASM
    // memory, another run's storage, or an overlapping series within this run.
    let mut numbers = Vec::with_capacity(
        output.timeline.timestamps.len() + output.diagnostics.values().map(Vec::len).sum::<usize>(),
    );
    numbers.extend_from_slice(&output.timeline.timestamps);
    for values in output.diagnostics.values() {
        numbers.extend(values.iter().map(|value| value.unwrap_or(f64::NAN)));
    }
    let numbers = Float64Array::from(numbers.as_slice());
    let mut flags = Vec::with_capacity(
        output.raw.len()
            + output.confirmed.len()
            + output.timeline.raw.len()
            + output.timeline.confirmed.len(),
    );
    for values in [
        &output.timeline.raw,
        &output.timeline.confirmed,
        &output.raw,
        &output.confirmed,
    ] {
        flags.extend(values.iter().map(|value| match value {
            None => -1,
            Some(false) => 0,
            Some(true) => 1,
        }));
    }
    let flags = Int8Array::from(flags.as_slice());
    let mut flag_offset = 0;
    let mut flag_view = |length| -> Result<JsValue, JsValue> {
        let next = end(flag_offset, length)?;
        let view = flags.subarray(flag_offset, next);
        flag_offset = next;
        Ok(view.into())
    };
    let result = Object::new();
    let timeline = Object::new();
    let mut number_offset = end(0, output.timeline.timestamps.len())?;
    Reflect::set(
        &timeline,
        &"timestamps".into(),
        &numbers.subarray(0, number_offset),
    )?;
    Reflect::set(
        &timeline,
        &"raw".into(),
        &flag_view(output.timeline.raw.len())?,
    )?;
    Reflect::set(
        &timeline,
        &"confirmed".into(),
        &flag_view(output.timeline.confirmed.len())?,
    )?;
    Reflect::set(&result, &"timeline".into(), &timeline)?;
    let diagnostics = Object::new();
    for (name, values) in &output.diagnostics {
        let next = end(number_offset, values.len())?;
        Reflect::set(
            &diagnostics,
            &name.as_str().into(),
            &numbers.subarray(number_offset, next),
        )?;
        number_offset = next;
    }
    Reflect::set(&result, &"diagnostics".into(), &diagnostics)?;
    Reflect::set(&result, &"raw".into(), &flag_view(output.raw.len())?)?;
    Reflect::set(
        &result,
        &"confirmed".into(),
        &flag_view(output.confirmed.len())?,
    )?;
    Reflect::set(
        &result,
        &"summary".into(),
        &output
            .summary
            .serialize(&serde_wasm_bindgen::Serializer::json_compatible())
            .map_err(super::error)?,
    )?;
    Ok(result.into())
}
