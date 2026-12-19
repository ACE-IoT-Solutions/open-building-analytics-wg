//! Focused 24-control actor; not a public request/FDD or 124-case replay.
//! Complete actual Results are flushed before unwrap or expected comparisons.
use super::super::{
    defaults::Rule,
    fingerprint, fingerprint_safe,
    parameter_dict::{Dictionary, Key},
    source_escape, spike_failure, spike_inputs,
    spike_whole_controls::{compare, digest, read, typed},
    wire::{self, Value},
};
use super::{Parameters, Resolved};
use serde_json::{json, Value as Json};
use std::{
    io::{self, Write},
    path::Path,
};
const MANIFEST_SHA: &str = "2d4306cab138f11dc16bc475c0067b95543115c907e0437f9a8fde5e3525ed37";

fn emit(case: &str, phase: &str, actual: Json) {
    let mut stream = io::stdout().lock();
    writeln!(
        stream,
        "\nOBA_SENSOR_FINGERPRINT_ACTUAL\t{}",
        json!({"caseId":case,"phase":phase,"actual":actual})
    )
    .expect("exclusive raw stream");
    stream.flush().expect("flush before unwrap/compare");
}
fn key(value: &Key) -> Json {
    match value {
        Key::None => json!({"kind":"None"}),
        Key::Boolean(v) => json!({"kind":"Boolean","value":v}),
        Key::Integer(v) => json!({"kind":"Integer","decimal":v.to_str_radix(10)}),
        Key::Float(v) => json!({"kind":"Float","binary64Bits":format!("{:016x}",v.to_bits())}),
        Key::Text(v) => json!({"kind":"String","value":v}),
    }
}
fn dictionary(value: &Dictionary) -> Json {
    json!({"entries":value.entries.iter().map(|(k,v)|
        json!({"key":key(k),"value":typed(v)})).collect::<Vec<_>>()})
}
fn resolved(value: &Parameters) -> Json {
    json!({"values":value.values.iter().map(|(k,v)|json!({"key":k,"value":match v {
        Resolved::Raw(v)=>json!({"variant":"Raw","body":typed(v)}),
        Resolved::Float(v)=>json!({"variant":"Float","binary64Bits":format!("{:016x}",v.to_bits())})
    }})).collect::<Vec<_>>(),"keys":value.keys.as_ref().map(|v|
        json!({"order":v.order.iter().map(key).collect::<Vec<_>>(),
            "foreign":v.foreign.iter().map(|(k,v)|json!({"key":key(k),"value":typed(v)})).collect::<Vec<_>>()}))})
}
fn returned<E: std::fmt::Debug>(value: &Result<Value, E>) -> Json {
    match value {
        Ok(v) => json!({"variant":"Ok","body":typed(v)}),
        Err(e) => json!({"variant":"Err","completeTypedDebug":format!("{e:?}")}),
    }
}
fn text_result<E: std::fmt::Debug>(value: &Result<String, E>) -> Json {
    match value {
        Ok(v) => json!({"variant":"Ok","utf8":v}),
        Err(e) => json!({"variant":"Err","completeTypedDebug":format!("{e:?}")}),
    }
}
fn field<'a>(value: &'a Value, name: &str) -> &'a Value {
    value.get(name).expect("frozen field")
}
fn text(value: &Value) -> &str {
    match value {
        Value::String(v) => v,
        _ => panic!("frozen text"),
    }
}
fn safe_entries(value: &Value) -> Value {
    match value {
        Value::Object(entries) => Value::Array(
            entries
                .iter()
                .map(|(k, v)| Value::Array(vec![Value::String(k.clone()), v.clone()]))
                .collect(),
        ),
        _ => panic!("actual safe mapping owner returned nonobject"),
    }
}
fn success_compare(
    expected: &Value,
    direct: &Value,
    direct_json: &str,
    record: &Value,
    record_json: &str,
    fingerprint: &str,
) -> Result<(), String> {
    if text(field(expected, "kind")) != "Fingerprint" {
        return Err("unexpected delay success".into());
    }
    compare(
        &safe_entries(direct),
        field(expected, "directSafeEntries"),
        "/safeEntries",
        false,
    )?;
    compare(record, field(expected, "record"), "/record", false)?;
    for (name, actual) in [
        ("directJson", direct_json),
        ("recordJson", record_json),
        ("fingerprint", fingerprint),
    ] {
        if text(field(expected, name)) != actual {
            return Err(format!("{name} bytes differ"));
        }
    }
    Ok(())
}
fn exception_compare(expected: &Value, actual: Option<&Value>) -> Result<(), String> {
    if text(field(expected, "kind")) != "ConfirmationException" {
        return Err("unexpected delay error".into());
    }
    let actual = actual.ok_or("actual original escape was not recognized")?;
    let refusal = actual
        .get("sourceRefusal")
        .ok_or("missing actual refusal")?;
    for name in ["sourceType", "phase", "message"] {
        compare(field(refusal, name), field(expected, name), name, false)?;
    }
    Ok(())
}

#[test]
fn corrected_twenty_four_raw_before_compare() {
    let root = std::env::var("OBA_SENSOR_FINGERPRINT24_ROOT").expect("exclusive input root");
    let manifest_raw =
        std::fs::read(Path::new(&root).join("MANIFEST.json")).expect("manifest bytes");
    assert_eq!(digest(&manifest_raw), MANIFEST_SHA);
    let manifest: Json = serde_json::from_slice(&manifest_raw).expect("fixture manifest");
    let cases = manifest["cases"].as_array().expect("closed membership");
    assert_eq!(cases.len(), 24);
    for case in cases {
        let id = case["caseId"].as_str().expect("identity");
        let request_raw = read(&case["files"]["request"]);
        let expected_raw = read(&case["files"]["expected"]);
        emit(
            id,
            "input",
            json!({"rawUtf8":std::str::from_utf8(&request_raw).expect("fixture UTF8"),
            "requestSha256":digest(&request_raw),"expectedSha256":digest(&expected_raw),
            "scope":"focused owned parameter phase, not full public/FDD request"}),
        );
        let parsed = wire::parse(&request_raw);
        emit(id, "parsed", returned(&parsed));
        let request = parsed.expect("actual parse after raw capture");
        let rule = match text(field(&request, "ruleId")) {
            "SV-RANGE" => Rule::Range,
            "SV-STALE" => Rule::Stale,
            _ => panic!("frozen rule"),
        };
        let constructed = Dictionary::construct(field(&request, "pairs"));
        emit(
            id,
            "constructed",
            match &constructed {
                Ok(v) => json!({"variant":"Ok","body":dictionary(v)}),
                Err(e) => json!({"variant":"Err","completeTypedDebug":format!("{e:?}")}),
            },
        );
        let constructed = constructed.expect("actual dictionary after raw capture");
        let parameters = super::resolve_constructed(rule, &[], constructed.clone());
        emit(
            id,
            "resolved",
            match &parameters {
                Ok(v) => json!({"variant":"Ok","body":resolved(v)}),
                Err(e) => json!({"variant":"Err","completeTypedDebug":format!("{e:?}")}),
            },
        );
        let parameters = parameters.expect("actual resolution after raw capture");
        let delay = parameters.delay(rule);
        emit(
            id,
            "delay",
            match &delay {
                Ok(v) => json!({"variant":"Ok","binary64Bits":format!("{:016x}",v.to_bits())}),
                Err(e) => json!({"variant":"Err","completeTypedDebug":format!("{e:?}")}),
            },
        );
        if let Err(error) = delay {
            let error =
                spike_inputs::Error::Runner(spike_failure::Error::ConfirmationParameter(error));
            let actual = source_escape::envelope(rule, &error);
            emit(
                id,
                "escape",
                json!({"error":format!("{error:?}"),"completeEnvelope":actual.as_ref().map(typed),
                "safeAndFingerprintReached":false}),
            );
            let expected = wire::parse(&expected_raw).expect("independent expected JSON");
            let comparison = exception_compare(&expected, actual.as_ref());
            emit(id, "comparison", json!({"error":comparison.as_ref().err()}));
            comparison.unwrap_or_else(|e| panic!("first fingerprint24 mismatch {id}: {e}"));
            continue;
        }
        let direct = fingerprint_safe::mapping(&constructed);
        emit(id, "direct-safe", returned(&direct));
        let direct = direct.expect("actual direct-safe after raw capture");
        let direct_json = wire::fingerprint_json(&direct);
        emit(id, "direct-json", text_result(&direct_json));
        let direct_json = direct_json.expect("actual direct encoding after raw capture");
        let record = parameters.fingerprint_record(rule, true);
        emit(id, "record", returned(&record));
        let record = record.expect("actual record after raw capture");
        let record_json = wire::fingerprint_json(&record);
        emit(id, "record-json", text_result(&record_json));
        let record_json = record_json.expect("actual record encoding after raw capture");
        let actual_fingerprint = fingerprint::parameters(rule, &parameters, true);
        emit(id, "fingerprint", text_result(&actual_fingerprint));
        let actual_fingerprint = actual_fingerprint.expect("actual fingerprint after raw capture");
        let expected = wire::parse(&expected_raw).expect("independent expected JSON");
        let comparison = success_compare(
            &expected,
            &direct,
            &direct_json,
            &record,
            &record_json,
            &actual_fingerprint,
        );
        emit(id, "comparison", json!({"error":comparison.as_ref().err()}));
        comparison.unwrap_or_else(|e| panic!("first fingerprint24 mismatch {id}: {e}"));
    }
}
