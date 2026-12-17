//! Closed original36 numeric scientific projection, separate from legacy DTO.
use super::{engine, physical, quality, raw};
use serde_json::{json, Value};
use sha2::{Digest, Sha256};

fn bits(value: f64) -> Value {
    json!(format!("{:016x}", value.to_bits()))
}
fn columns(input: &Value) -> Vec<(String, Vec<Option<f64>>)> {
    input["columns"]
        .as_array()
        .unwrap()
        .iter()
        .map(|pair| {
            (
                pair[0].as_str().unwrap().into(),
                pair[1]
                    .as_array()
                    .unwrap()
                    .iter()
                    .map(|value| {
                        if value.is_null() {
                            None
                        } else {
                            Some(value.as_f64().unwrap())
                        }
                    })
                    .collect(),
            )
        })
        .collect()
}
fn ticks(input: &Value) -> Vec<i64> {
    input["ticks"]
        .as_array()
        .unwrap()
        .iter()
        .map(|value| value.as_i64().unwrap())
        .collect()
}
fn quality(input: quality::FrameQuality) -> Value {
    let roles: serde_json::Map<String, Value> = input
        .roles
        .into_iter()
        .map(|role| {
            (
                role.role,
                json!({"valid_sample_count":role.good,"invalid_sample_count":role.bad,
            "valid_coverage":bits(role.coverage),"reason_counts":role.reason_counts,
            "quality_confidence":bits(role.confidence)}),
            )
        })
        .collect();
    json!({"valid_sample_count":input.good,"invalid_sample_count":input.bad,
        "valid_coverage":bits(input.coverage),"reason_counts":input.reason_counts,
        "quality_confidence":bits(input.confidence),"roles":roles})
}
fn projection(result: engine::Assessment) -> Value {
    let gate = result.gate.map(|gate| {
        let mut out = json!({"gate_kind":"hydronic_flow","gate_applied":gate.applied,
            "gate_source":gate.source,"active_sample_count":gate.count,
            "active_coverage_pct":bits(gate.coverage)});
        if let Some(delay) = gate.delay {
            out["startup_delay_seconds"] = bits(delay);
        }
        out
    });
    let mut out = json!({"status":result.status,"missing_roles":result.missing_roles,
        "gate":gate,"proofSource":result.proof_source,"quality":result.quality.map(quality),
        "qualityBelowMinimum":result.quality_below_minimum,
        "qualityConfidence":result.quality_confidence.map(bits),
        "fault_hours":null,"fault_pct":null,"sample_count":0,"fault_sample_count":0,
        "raw_fault":null,"confirmed_fault":null,"tupleFaultHours":null,
        "summaryNotes":null,"activeHours":null,"totalSampleCount":null});
    if let Some(summary) = result.summary {
        out["fault_hours"] = bits(summary.fault_hours);
        out["fault_pct"] = bits(summary.fault_pct);
        out["sample_count"] = json!(summary.sample_count);
        out["fault_sample_count"] = json!(summary.fault_sample_count);
        out["raw_fault"] = json!(summary.raw);
        out["confirmed_fault"] = json!(summary.confirmed);
        out["tupleFaultHours"] = bits(summary.tuple_fault_hours);
        out["summaryNotes"] = json!(summary.notes);
        out["activeHours"] = summary.active_hours_metric.map(bits).unwrap_or(Value::Null);
        out["totalSampleCount"] = json!(summary.total_sample_count);
    }
    out
}

struct BoundedFixture(Vec<u8>);
impl std::io::Write for BoundedFixture {
    fn write(&mut self, bytes: &[u8]) -> std::io::Result<usize> {
        if self
            .0
            .len()
            .checked_add(bytes.len())
            .is_none_or(|size| size > 8770291)
        {
            return Err(std::io::Error::new(
                std::io::ErrorKind::InvalidData,
                "Decoded fixture exceeds its declared size",
            ));
        }
        self.0.extend_from_slice(bytes);
        Ok(bytes.len())
    }
    fn flush(&mut self) -> std::io::Result<()> {
        Ok(())
    }
}
#[test]
fn decoded_fixture_writer_enforces_declared_limit() {
    use std::io::Write;
    let mut output = BoundedFixture(Vec::new());
    output.write_all(&[1, 2]).unwrap();
    let before = output.0.clone();
    assert!(output.write(&vec![0; 8770291]).is_err());
    assert_eq!(output.0, before);
}
fn composition_packet(root: &std::path::Path) -> Vec<u8> {
    use sha2::{Digest, Sha256};
    let path =
        "docs/evidence/cw3-primary-native-private-20261217/_generated/typed-composition36.json";
    let source =
        "docs/evidence/cw3-primary-native-private-20261217/_generated/typed-composition36.json.xz";
    let manifest: Value =
        serde_json::from_slice(&std::fs::read(root.join("manifest.json")).unwrap()).unwrap();
    assert_eq!(manifest["formatVersion"], 2);
    assert_eq!(
        manifest["compressed"],
        json!([{"path": path, "source": source,
        "codec":"xz-lzma2-crc64", "compressedBytes":34816,
        "compressedSha256":"568accb1b1d1d10ceaac35f6e582dc22331a1e030b071b14ef92d92c519cd14d", "decodedBytes":8770291,
        "decodedSha256":"9b4ac3fafbcc85897811dff9205210516324f28b0684ad047a7d4fefb8227c8e"}])
    );
    let logical = manifest["files"]
        .as_array()
        .unwrap()
        .iter()
        .filter(|item| item["path"] == path)
        .collect::<Vec<_>>();
    assert_eq!(logical.len(), 1);
    assert_eq!(
        logical[0]["sha256"],
        "9b4ac3fafbcc85897811dff9205210516324f28b0684ad047a7d4fefb8227c8e"
    );
    assert!(
        !root.join(path).exists(),
        "Decoded fixture has one declared compressed owner"
    );
    assert!(!std::fs::symlink_metadata(root.join(source))
        .unwrap()
        .file_type()
        .is_symlink());
    let encoded = std::fs::read(root.join(source)).unwrap();
    assert_eq!(encoded.len(), 34816);
    assert_eq!(
        format!("{:x}", Sha256::digest(&encoded)),
        "568accb1b1d1d10ceaac35f6e582dc22331a1e030b071b14ef92d92c519cd14d"
    );
    let mut bounded = BoundedFixture(Vec::new());
    lzma_rs::xz_decompress(&mut std::io::Cursor::new(encoded), &mut bounded).unwrap();
    let decoded = bounded.0;
    assert_eq!(decoded.len(), 8770291);
    assert_eq!(
        format!("{:x}", Sha256::digest(&decoded)),
        "9b4ac3fafbcc85897811dff9205210516324f28b0684ad047a7d4fefb8227c8e"
    );
    decoded
}
#[test]
fn first_complete_typed_numeric_science36() {
    let root = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("_generated/test-fixtures");
    let bytes = composition_packet(&root);
    assert_eq!(
        format!("{:x}", Sha256::digest(&bytes)),
        "9b4ac3fafbcc85897811dff9205210516324f28b0684ad047a7d4fefb8227c8e"
    );
    let packet: Value = serde_json::from_slice(&bytes).unwrap();
    let output = std::env::var("OBA_CW3_COMPOSITION_OUTPUT").unwrap_or_else(|_| {
        format!(
            "/tmp/oba-cw3-composition-{}-{}",
            std::process::id(),
            std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap()
                .as_nanos()
        )
    });
    let output = std::path::Path::new(&output);
    assert!(!output.exists());
    std::fs::create_dir_all(output).unwrap();
    let cases = packet["cases"].as_array().unwrap();
    assert_eq!(cases.len(), 36);
    for case in cases {
        let input = &case["input"];
        let input = engine::Input {
            ticks: ticks(input),
            columns: columns(input),
            weather: Some(engine::Weather {
                ticks: ticks(&input["weather"]),
                columns: columns(&input["weather"]),
            }),
        };
        let config = engine::Configuration {
            raw: raw::Parameters::default(),
            physical: physical::Parameters {
                require_operational_gate: 1.0,
                startup_delay_min: 10.0,
                minimum_active_coverage_pct: 5.0,
            },
            require_run_proof: Some(1.0),
            binding_resolved: case["bindingResolved"].as_bool().unwrap(),
            confirm_seconds: 900.0,
            poll_seconds: case["pollSeconds"].as_f64().unwrap(),
            minimum_valid_coverage: 0.5,
        };
        let actual = engine::evaluate(
            raw::Rule::from_source_id(case["identity"]["sourceSqlRuleId"].as_str().unwrap())
                .unwrap(),
            &input,
            &config,
        )
        .map(projection);
        let actual = match actual {
            Ok(value) => value,
            Err(error) => json!({"developmentError":format!("{error}")}),
        };
        let expected = &case["expectedScientificProjection"];
        let passed = actual == *expected;
        let id = case["caseId"].as_str().unwrap();
        std::fs::write(
            output.join(format!("{id}.json")),
            serde_json::to_vec_pretty(
                &json!({"caseId":id,"actual":actual,"expected":expected,"pass":passed}),
            )
            .unwrap(),
        )
        .unwrap();
        assert!(passed, "{id}: FIRST body saved in {}", output.display());
    }
}
