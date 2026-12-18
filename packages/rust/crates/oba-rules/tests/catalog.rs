//! Definitions without kernels remain describable and fail before observation processing.
use oba_rules::{describe, evaluate, metadata, require_native, Inputs, Params, RuleState};
use std::{
    collections::{BTreeMap, BTreeSet},
    fs,
    path::PathBuf,
};

// Public numeric metadata is binary64; literal source TEXT remains an exact string.
// The build serializer may normalize exponent spelling without changing a value.
fn assert_metadata(actual: &serde_json::Value, expected: &serde_json::Value, path: &str) {
    use serde_json::Value;
    match (actual, expected) {
        (Value::Number(a), Value::Number(b)) => {
            if path.ends_with("/revision") || path.ends_with("/ruleNumber") {
                assert_eq!(
                    a.as_u64().unwrap(),
                    b.as_u64().unwrap(),
                    "Integer metadata differs at {path}"
                );
                return;
            }
            if let (Some(a), Some(b)) = (a.as_i64(), b.as_i64()) {
                assert_eq!(a, b, "Integer metadata differs at {path}");
                return;
            }
            if let (Some(a), Some(b)) = (a.as_u64(), b.as_u64()) {
                assert_eq!(a, b, "Integer metadata differs at {path}");
                return;
            }
            let (a, b) = (a.as_f64().unwrap(), b.as_f64().unwrap());
            assert!(
                a.is_finite() && b.is_finite(),
                "Nonfinite metadata at {path}"
            );
            assert_eq!(
                a.to_bits(),
                b.to_bits(),
                "Numeric metadata bits differ at {path}"
            );
        }
        (Value::Array(a), Value::Array(b)) => {
            assert_eq!(a.len(), b.len(), "Metadata array length differs at {path}");
            for (index, (a, b)) in a.iter().zip(b).enumerate() {
                assert_metadata(a, b, &format!("{path}/{index}"));
            }
        }
        (Value::Object(a), Value::Object(b)) => {
            assert_eq!(
                a.keys().collect::<Vec<_>>(),
                b.keys().collect::<Vec<_>>(),
                "Metadata keys differ at {path}"
            );
            for (key, a) in a {
                assert_metadata(a, &b[key], &format!("{path}/{key}"));
            }
        }
        _ => assert_eq!(actual, expected, "Metadata differs at {path}"),
    }
}

#[test]
fn catalog_separates_definitions_from_native_capabilities() {
    let cards = metadata();
    let root = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../../..");
    let mut expected = BTreeMap::new();
    for family in fs::read_dir(root.join("rules")).unwrap() {
        let family = family.unwrap().path();
        if !family.is_dir() {
            continue;
        }
        for entry in fs::read_dir(family).unwrap() {
            let path = entry.unwrap().path().join("card.yaml");
            if path.is_file() {
                let card: serde_json::Value =
                    serde_json::from_slice(&fs::read(path).unwrap()).unwrap();
                let id = card["id"].as_str().unwrap().to_owned();
                assert!(
                    expected.insert(id, card).is_none(),
                    "Duplicate maintained card ID"
                );
            }
        }
    }
    let actual: BTreeMap<_, _> = cards
        .iter()
        .map(|card| (card["id"].as_str().unwrap().to_owned(), card.clone()))
        .collect();
    assert_eq!(actual.len(), cards.len(), "Duplicate compiled card ID");
    assert_eq!(
        actual.keys().collect::<Vec<_>>(),
        expected.keys().collect::<Vec<_>>()
    );
    for (id, card) in &actual {
        assert_metadata(card, &expected[id], id);
    }
    let source: BTreeSet<_> = (1..=15).map(|n| format!("openfdd.fc{n}")).collect();
    let apar: BTreeSet<_> = (1..=28).map(|n| format!("apar.r{n:02}")).collect();
    assert_eq!(source.len(), 15);
    assert_eq!(apar.len(), 28);
    assert_eq!(
        cards
            .iter()
            .filter(|card| card["pipeline"].get("profile").is_some())
            .count(),
        15
    );
    for id in &apar {
        let card = describe(id).unwrap();
        assert_eq!(card["status"], "draft");
        assert_eq!(card["specVersion"], "0.4.0");
        for (language, entry) in card["implementations"].as_object().unwrap() {
            if matches!(language.as_str(), "rust" | "python" | "r" | "axon" | "sql") {
                assert_eq!(entry["status"], "implemented");
                assert!(root.join(entry["path"].as_str().unwrap()).is_file());
                if language == "r" {
                    assert_eq!(entry["path"], "packages/r/R/apar-api.R");
                }
                if language == "axon" {
                    assert_eq!(entry["path"], "packages/axon/native/apar/api.axon");
                }
                if language == "sql" {
                    assert_eq!(
                        entry["path"],
                        format!(
                            "packages/sql/apar/rules/{}.sql",
                            id.strip_prefix("apar.").unwrap()
                        )
                    );
                }
            } else {
                assert_eq!(entry["status"], "not_implemented");
                assert!(entry["path"].is_null());
            }
        }
        require_native(id).unwrap();
        assert!(evaluate(
            id,
            &Inputs {
                timestamps: vec![f64::NAN],
                columns: BTreeMap::new()
            },
            &Params::new()
        )
        .unwrap_err()
        .contains("apar_binding"));
        assert!(RuleState::new(id, &Params::new())
            .err()
            .unwrap()
            .contains("batch_only"));
    }
    let native: Vec<_> = cards
        .iter()
        .filter(|card| card["implementations"]["rust"]["status"] != "not_implemented")
        .collect();
    assert_eq!(native.len(), 97);
    let screening: BTreeSet<_> = [
        "ahu-ducthi",
        "ahu-satdev",
        "ahu-simul",
        "cmd-1",
        "dmp-1",
        "vlv-1",
    ]
    .map(|slug| format!("openfdd.{slug}"))
    .into_iter()
    .collect();
    let expected_native: BTreeSet<_> = (1..=15)
        .map(|n| format!("g36.mzvav.fc{n:02}"))
        .chain(std::iter::once("oba.sensor.flatline".to_owned()))
        .chain(source)
        .chain(apar.iter().cloned())
        .chain(screening.iter().cloned())
        .chain((1..=6).map(|n| format!("openfdd.econ-{n}")))
        .chain(["openfdd.reset-1", "openfdd.trim-1"].map(str::to_owned))
        .chain(
            [
                "openfdd.sched-1",
                "openfdd.sched-247",
                "openfdd.sched-motor-offhrs",
                "openfdd.short-cycle",
            ]
            .map(str::to_owned),
        )
        .chain(
            [
                "vpacc.airflow",
                "vpacc.zone-temperature",
                "vpacc.reheat-differential",
            ]
            .map(str::to_owned),
        )
        .chain(
            cards
                .iter()
                .filter(|card| card["pipeline"].get("aircx").is_some())
                .map(|card| card["id"].as_str().unwrap().to_owned()),
        )
        .collect();
    let native_ids: BTreeSet<_> = native
        .iter()
        .map(|card| card["id"].as_str().unwrap().to_owned())
        .collect();
    assert_eq!(native_ids, expected_native);
    assert!(expected_native
        .union(&apar)
        .all(|id| actual.contains_key(id)));
    for id in &screening {
        assert!(require_native(id).is_ok());
        assert!(RuleState::new(id, &Params::new())
            .err()
            .unwrap()
            .contains("batch_only"));
        assert!(evaluate(
            id,
            &Inputs {
                timestamps: vec![f64::NAN],
                columns: BTreeMap::new()
            },
            &Params::new()
        )
        .unwrap_err()
        .contains("screening_binding"));
    }
    for number in 1..=15 {
        let id = format!("openfdd.fc{number}");
        let card = describe(&id).unwrap();
        assert!(card["pipeline"]["profile"]["sourceRuleId"]
            .as_str()
            .unwrap()
            .starts_with(&format!("FC{number}")));
        assert!(require_native(&id).is_ok());
        assert!(RuleState::new(&id, &Params::new())
            .err()
            .unwrap()
            .contains("batch_only"));
        let malformed = Inputs {
            timestamps: vec![f64::NAN],
            columns: BTreeMap::new(),
        };
        assert!(evaluate(&id, &malformed, &Params::new())
            .unwrap_err()
            .contains("Required Source column missing"));
    }
    assert!(describe("unknown.rule")
        .unwrap_err()
        .contains("Unknown rule"));
}

#[test]
fn metadata_number_spelling_does_not_change_binary64_value() {
    let a = serde_json::from_str("1e-06").unwrap();
    let b = serde_json::from_str("1e-6").unwrap();
    assert_metadata(&a, &b, "parameter/default");
}

#[test]
#[should_panic(expected = "Numeric metadata bits differ")]
fn metadata_comparison_rejects_real_ulp_drift() {
    let a = serde_json::from_str("0.49999999999999994").unwrap();
    let b = serde_json::from_str("0.5").unwrap();
    assert_metadata(&a, &b, "parameter/default");
}

#[test]
#[should_panic(expected = "Integer metadata differs")]
fn metadata_revision_comparison_keeps_exact_large_integer_identity() {
    let a = serde_json::from_str("9007199254740992").unwrap();
    let b = serde_json::from_str("9007199254740993").unwrap();
    assert_metadata(&a, &b, "card/revision");
}

#[test]
#[should_panic(expected = "Metadata differs")]
fn source_literal_text_is_not_numeric_metadata() {
    assert_metadata(
        &serde_json::json!("1e-06"),
        &serde_json::json!("1e-6"),
        "source/literalText",
    );
}
