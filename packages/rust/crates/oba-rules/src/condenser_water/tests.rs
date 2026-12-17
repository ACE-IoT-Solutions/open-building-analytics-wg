//! Source components only, not installed/positive physical SDK qualification.
use super::*;
use serde_json::{json, Value};
use sha2::{Digest, Sha256};
use std::fmt::Write;
fn root() -> std::path::PathBuf {
    std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("bundle")
}
fn output(name: &str) -> std::path::PathBuf {
    let base = std::env::var("OBA_CW3_RUST_PUBLIC_OUTPUT").unwrap_or_else(|_| {
        format!(
            "/tmp/oba-cw3-public-test-{}-{}",
            std::process::id(),
            std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .unwrap()
                .as_nanos()
        )
    });
    let path = std::path::Path::new(&base).join(name);
    assert!(!path.exists());
    std::fs::create_dir_all(&path).unwrap();
    path
}
#[test]
fn first_default_unavailable_before_raw_decoding() {
    for selector in RULES.into_iter().chain(["not-a-rule", ""]) {
        for raw in [b"not json".as_slice(), b"\xff", b"NaN"] {
            let error = evaluate_raw(selector, raw).unwrap_err();
            let cards = [
                include_str!("../../bundle/rules/openfdd/cw-apr-1/card.yaml"),
                include_str!("../../bundle/rules/openfdd/cw-fan-1/card.yaml"),
                include_str!("../../bundle/rules/openfdd/cw-opt-1/card.yaml"),
            ];
            let admitted_cards = cards.iter().all(|body| {
                let card: Value = serde_json::from_str(body).unwrap();
                let global = &card["implementations"]["rust"];
                assert_eq!(global["status"], "not_implemented");
                assert!(global["path"].is_null());
                let cap = &global["profiles"][PROFILE];
                match cap["status"].as_str().unwrap() {
                    "not_implemented" => {
                        assert!(cap["path"].is_null());
                        false
                    }
                    "implemented" => {
                        assert_eq!(
                            cap["path"],
                            "packages/rust/crates/oba-rules/src/condenser_water/mod.rs"
                        );
                        true
                    }
                    other => panic!("Unexpected physical state {other}"),
                }
            });
            let expected = if !admitted_cards {
                "profile_unavailable"
            } else if RULES.contains(&selector) {
                "strict_json"
            } else {
                "rule_identity"
            };
            assert_eq!(error.code(), expected);
            assert_eq!(error.path(), "");
        }
    }
}
#[test]
fn first_conversion45_exact_bits_and_two_duration_routes() {
    let bytes =
        std::fs::read(root().join(
            "docs/evidence/cw3-primary-public-source-20261217/_generated/si-conversion45.json",
        ))
        .unwrap();
    assert_eq!(
        format!("{:x}", Sha256::digest(&bytes)),
        "e61c2dc61dd5cf6b6564006fa8f41b944b728a5ffb2243d99f9c752a37d4baf6"
    );
    let packet: Value = serde_json::from_slice(&bytes).unwrap();
    let folder = output("conversion45");
    assert_eq!(packet["cases"].as_array().unwrap().len(), 45);
    for case in packet["cases"].as_array().unwrap() {
        let number = f64::from_bits(
            u64::from_str_radix(case["input"]["bits"].as_str().unwrap(), 16).unwrap(),
        );
        let value = units::operation(
            case["operation"].as_str().unwrap(),
            number,
            "/declared/cell",
        );
        let actual = match &value {
            Ok(v) => json!({"kind":"return","bits":format!("{:016x}",v.to_bits())}),
            Err(e) => json!({"kind":"refusal","code":e.code()}),
        };
        let expected = if case["expected"]["kind"] == "return" {
            json!({"kind":"return","bits":case["expected"]["value"]["bits"]})
        } else {
            case["expected"].clone()
        };
        let id = case["caseId"].as_str().unwrap();
        std::fs::write(
            folder.join(format!("{id}.json")),
            serde_json::to_vec_pretty(&json!({"caseId":id,"actual":actual,"expected":expected}))
                .unwrap(),
        )
        .unwrap();
        assert_eq!(actual, expected, "{id}");
        if !case["sourceRemultipliedSeconds"].is_null() {
            let p=parameters::prepare(&json!({"adapter":"canonical-si-v1","pollSeconds":300.0,"overrides":{"confirmationSeconds":number}})).unwrap();
            assert_eq!(
                format!("{:016x}", p.confirm_seconds.to_bits()),
                case["sourceRemultipliedSeconds"]["bits"].as_str().unwrap()
            );
        }
    }
}
#[test]
fn first_strict_kind_unicode_depth_and_opaque_quantity() {
    let folder = output("strict-controls");
    let mut sequence = 0usize;
    let mut observed = |raw: &[u8]| {
        let result = json::parse(raw);
        let actual = match &result {
            Ok(value) => json!({"kind":"return","value":value}),
            Err(error) => json!({"kind":"refusal","envelope":error.envelope("")}),
        };
        let mut bytes = String::new();
        for byte in raw {
            write!(&mut bytes, "{byte:02x}").unwrap();
        }
        std::fs::write(
            folder.join(format!("{sequence:03}.json")),
            serde_json::to_vec_pretty(&json!({"rawHex":bytes,"actual":actual})).unwrap(),
        )
        .unwrap();
        sequence += 1;
        result
    };
    for text in [
        r#"{"x":1,"x":2}"#,
        r#"{"x":1,"\u0078":2}"#,
        r#"{"x":[{"y":1,"y":2}]}"#,
        "NaN",
        "Infinity",
        r#""\ud800""#,
        r#""\udfff""#,
        r#"{"\ud800":0}"#,
    ] {
        assert_eq!(observed(text.as_bytes()).unwrap_err().code(), "strict_json");
    }
    assert_eq!(observed(b"\xff").unwrap_err().code(), "strict_json");
    for depth in [95, 96] {
        observed(format!("{}0{}", "[".repeat(depth), "]".repeat(depth)).as_bytes()).unwrap();
    }
    assert_eq!(
        observed(format!("{}0{}", "[".repeat(97), "]".repeat(97)).as_bytes())
            .unwrap_err()
            .code(),
        "strict_json"
    );
    assert_eq!(observed(br#""\ud83d\ude80""#).unwrap(), json!("🚀"));
    assert!(observed(br#""[{\"}]""#).is_ok());
    for text in ["-0", "-1e-400"] {
        assert_eq!(
            units::finite(&observed(text.as_bytes()).unwrap(), "columns", "/x")
                .unwrap()
                .to_bits(),
            (-0.0f64).to_bits()
        );
    }
    let marker = observed(br#"{"$serde_json::private::Number":"1"}"#).unwrap();
    assert_eq!(
        units::finite(&marker, "columns", "/x").unwrap_err().code(),
        "columns"
    );
    let error = units::convert("airflow-proof", &json!(1.0), true, "/x").unwrap_err();
    assert_eq!((error.code(), error.path()), ("unit_conversion", "/x"));
    assert_eq!(
        units::convert("airflow-proof", &json!(1.0), false, "/x").unwrap(),
        Some(1.0)
    );
}
#[test]
fn first_complete_raw_ingress_scientific21_components() {
    let fixture = root();
    let manifest: Value = serde_json::from_slice(
        &std::fs::read(fixture.join("spec/evaluation-profiles/_generated/cw3-primary-v1.json"))
            .unwrap(),
    )
    .unwrap();
    let cases = manifest["cases"].as_array().unwrap();
    assert_eq!(cases.len(), 21);
    let folder = output("scientific21");
    for case in cases {
        let read = |key: &str| {
            let bytes = std::fs::read(fixture.join(case[key]["path"].as_str().unwrap())).unwrap();
            assert_eq!(
                format!("{:x}", Sha256::digest(&bytes)),
                case[key]["sha256"].as_str().unwrap()
            );
            bytes
        };
        let bytes = read("request");
        let actual = super::evaluate(case["ruleId"].as_str().unwrap(), &bytes).unwrap();
        let expected: Value = serde_json::from_slice(&read("expected")).unwrap();
        let id = case["caseId"].as_str().unwrap();
        std::fs::write(
            folder.join(format!("{id}.json")),
            serde_json::to_vec_pretty(&json!({"caseId":id,"actual":actual,"expected":expected}))
                .unwrap(),
        )
        .unwrap();
        assert_eq!(
            actual,
            expected,
            "FIRST full scientific body retained {}",
            folder.display()
        );
    }
}

#[test]
fn predeclared_negative_zero_scalar_kinds_and_raw_immutability() {
    let folder = output("additional-scalar-controls");
    for (index, (raw, bits)) in [
        ("-0", 0x8000_0000_0000_0000u64),
        ("-0.0", 0x8000_0000_0000_0000),
        ("-0e0", 0x8000_0000_0000_0000),
        ("-1e-400", 0x8000_0000_0000_0000),
        ("0", 0),
        ("0.0", 0),
        ("1", 0x3ff0_0000_0000_0000),
        ("1.0", 0x3ff0_0000_0000_0000),
        ("9007199254740993", 0x4340_0000_0000_0000),
    ]
    .into_iter()
    .enumerate()
    {
        let bytes = raw.as_bytes().to_vec();
        let before = Sha256::digest(&bytes);
        let value = json::parse(&bytes).unwrap();
        let actual = units::finite(&value, "columns", "/x").unwrap().to_bits();
        std::fs::write(folder.join(format!("{index:03}.json")),serde_json::to_vec_pretty(&json!({"raw":raw,"numberKind":value.is_number(),"actualBits":format!("{actual:016x}"),"expectedBits":format!("{bits:016x}"),"rawUnchanged":Sha256::digest(&bytes)==before})).unwrap()).unwrap();
        assert!(value.is_number(), "{raw}");
        assert_eq!(actual, bits, "{raw}");
        assert_eq!(Sha256::digest(&bytes), before);
    }
    for (index, raw) in ["1e400", "-1e400"].into_iter().enumerate() {
        let value = json::parse(raw.as_bytes()).unwrap();
        let error = units::finite(&value, "columns", "/x").unwrap_err();
        std::fs::write(
            folder.join(format!("overflow-{index}.json")),
            serde_json::to_vec_pretty(
                &json!({"raw":raw,"numberKind":value.is_number(),"actual":error.envelope("")}),
            )
            .unwrap(),
        )
        .unwrap();
        assert!(value.is_number());
        assert_eq!(error.code(), "columns");
    }
    let bytes = br#"{"x":-0,"y":[-0,1e400]}"#;
    let before = Sha256::digest(bytes);
    let value = json::parse(bytes).unwrap();
    std::fs::write(folder.join("compound.json"),serde_json::to_vec_pretty(&json!({"raw":std::str::from_utf8(bytes).unwrap(),"actual":value,"rawUnchanged":Sha256::digest(bytes)==before})).unwrap()).unwrap();
    assert_eq!(
        units::finite(&value["x"], "columns", "/x")
            .unwrap()
            .to_bits(),
        (-0.0f64).to_bits()
    );
    assert_eq!(
        units::finite(&value["y"][0], "columns", "/y/0")
            .unwrap()
            .to_bits(),
        (-0.0f64).to_bits()
    );
    assert!(value["y"][1].is_number());
    assert_eq!(
        units::finite(&value["y"][1], "columns", "/y/1")
            .unwrap_err()
            .code(),
        "columns"
    );
    assert_eq!(Sha256::digest(bytes), before);
    let object = json::parse(br#"{"$serde_json::private::Number":"1"}"#).unwrap();
    std::fs::write(
        folder.join("ordinary-object.json"),
        serde_json::to_vec_pretty(&object).unwrap(),
    )
    .unwrap();
    assert!(object.is_object());
    assert!(!object.is_number());
}
