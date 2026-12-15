use oba_rules::{screening_profile as api, Params, RuleState};
use serde_json::{json, Value};
use std::{fs, path::PathBuf};
const IDS: [&str; 6] = [
    "openfdd.ahu-ducthi",
    "openfdd.ahu-satdev",
    "openfdd.ahu-simul",
    "openfdd.cmd-1",
    "openfdd.dmp-1",
    "openfdd.vlv-1",
];
fn root() -> PathBuf {
    std::env::var_os("OBA_SCREENING_TEST_ROOT")
        .map(PathBuf::from)
        .unwrap_or_else(|| PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../../.."))
}
fn native() -> bool {
    IDS.iter().all(|id| oba_rules::require_native(id).is_ok())
}
fn requests() -> Vec<Value> {
    fs::read_to_string(
        root().join("docs/evidence/source-screening-native-admission/_generated/requests.jsonl"),
    )
    .unwrap()
    .lines()
    .map(|line| serde_json::from_str(line).unwrap())
    .collect()
}
fn compare(a: &Value, b: &Value, path: &str) {
    if let Some(expected) = b.as_object() {
        let actual = a.as_object().unwrap();
        assert_eq!(
            actual.keys().collect::<Vec<_>>(),
            expected.keys().collect::<Vec<_>>(),
            "{path}"
        );
        for (name, value) in expected {
            compare(&actual[name], value, &format!("{path}/{name}"));
        }
    } else if let Some(expected) = b.as_array() {
        let actual = a.as_array().unwrap();
        assert_eq!(actual.len(), expected.len());
        for (i, (x, y)) in actual.iter().zip(expected).enumerate() {
            compare(x, y, &format!("{path}/{i}"));
        }
    } else if b.is_number() {
        assert_eq!(
            a.as_f64().unwrap().to_bits(),
            b.as_f64().unwrap().to_bits(),
            "{path}"
        );
    } else {
        assert_eq!(a, b, "{path}");
    }
}
#[test]
fn compiled_catalog_matches_positive_authority() {
    let mut expected = std::collections::BTreeSet::new();
    for family in fs::read_dir(root().join("rules")).unwrap() {
        let family = family.unwrap().path();
        if !family.is_dir() {
            continue;
        }
        for entry in fs::read_dir(family).unwrap() {
            let path = entry.unwrap().path().join("card.yaml");
            if !path.is_file() {
                continue;
            }
            let card: Value = serde_json::from_slice(&fs::read(path).unwrap()).unwrap();
            assert!(expected.insert(card["id"].as_str().unwrap().to_owned()));
        }
    }
    let actual: std::collections::BTreeSet<_> = oba_rules::metadata()
        .into_iter()
        .map(|card| card["id"].as_str().unwrap().to_owned())
        .collect();
    assert_eq!(actual, expected);
    for id in IDS {
        assert!(actual.contains(id));
    }
    if std::env::var_os("OBA_SCREENING_REQUIRE_NATIVE").is_some() {
        assert!(
            native(),
            "Temporary positive metadata must actually be compiled"
        );
    }
}
#[test]
fn public_unavailable_precedes_params_binding_and_input() {
    for id in IDS {
        let error = api::evaluate_exact(
            id,
            &api::ScreeningInput {
                timestamps: vec![],
                columns: Default::default(),
            },
            Some(&json!({"confirmationSeconds":true})),
            &Value::Null,
        )
        .unwrap_err();
        assert_eq!(
            error.code,
            if native() {
                "invalid_parameter"
            } else {
                "not_implemented"
            }
        );
        let error = RuleState::new(id, &Params::new()).err().unwrap();
        assert!(error.starts_with(if native() {
            "batch_only"
        } else {
            "not_implemented"
        }));
        assert!(oba_rules::evaluate(
            id,
            &oba_rules::Inputs {
                timestamps: vec![],
                columns: Default::default()
            },
            &Params::new()
        )
        .unwrap_err()
        .starts_with(if native() {
            "invalid_binding"
        } else {
            "not_implemented"
        }));
    }
}
#[test]
fn public_exact_and_plot_all_frozen_cases_when_registered() {
    if !native() {
        return;
    } // The physical positive catalog compiles the same public API.
    let data = requests();
    assert_eq!(data.len(), 183);
    let mut successes = 0;
    let mut refusals = 0;
    for row in data {
        let input = serde_json::from_value(row["input"].clone()).unwrap();
        let id = row["ruleId"].as_str().unwrap();
        let expected: Value = serde_json::from_str(
            &fs::read_to_string(root().join(row["expectedPath"].as_str().unwrap())).unwrap(),
        )
        .unwrap();
        let actual =
            api::evaluate_exact(id, &input, Some(&row["params"]), &row["screeningBinding"]);
        if expected.get("error").is_some() {
            let error = actual.unwrap_err();
            assert_eq!(error.code, "source_execution_error");
            assert_eq!(error.source_sql_state.as_deref(), Some("22003"));
            refusals += 1;
        } else {
            compare(&actual.unwrap(), &expected, "");
            let plot = serde_json::to_value(
                api::evaluate_for_plot(id, &input, Some(&row["params"]), &row["screeningBinding"])
                    .unwrap(),
            )
            .unwrap();
            for key in ["profileId", "raw", "confirmed", "summary", "sourceSummary"] {
                compare(&plot[key], &expected[key], key);
            }
            assert_eq!(
                plot["timeline"]["timestamps"].as_array().unwrap().len(),
                expected["raw"].as_array().unwrap().len()
            );
            assert!(plot.get("sourceExecution").is_none());
            successes += 1;
        }
    }
    assert_eq!((successes, refusals), (179, 4));
}
#[test]
fn exact_clock_domain_and_ordered_configuration_refusals() {
    if !native() {
        return;
    }
    let row = requests()
        .into_iter()
        .find(|r| r["ruleId"] == "openfdd.ahu-ducthi" && r["caseId"] == "fault")
        .unwrap();
    let mut input: api::ScreeningInput = serde_json::from_value(row["input"].clone()).unwrap();
    let hand: Value = serde_json::from_str(
        &fs::read_to_string(root().join(
            "docs/evidence/source-screening-native-admission/plotting-clock-hand-control.json",
        ))
        .unwrap(),
    )
    .unwrap();
    input.timestamps = hand["clock"]
        .as_array()
        .unwrap()
        .iter()
        .map(|token| api::ScreeningTimestamp::Utc(token.as_str().unwrap().into()))
        .collect();
    let exact = api::evaluate_exact(
        "openfdd.ahu-ducthi",
        &input,
        Some(&row["params"]),
        &row["screeningBinding"],
    )
    .unwrap();
    assert_eq!(exact["raw"], json!([true, true, true]));
    assert_eq!(
        exact["summary"]["faultSeconds"].as_f64().unwrap().to_bits(),
        0.000002f64.to_bits()
    );
    let error = api::evaluate_for_plot(
        "openfdd.ahu-ducthi",
        &input,
        Some(&row["params"]),
        &row["screeningBinding"],
    )
    .unwrap_err();
    assert_eq!(
        (error.code.as_str(), error.path.as_str()),
        ("unsupported_clock", "/timeline/timestamps")
    );
    let error = api::preflight_configuration(
        "openfdd.ahu-ducthi",
        Some(&json!({"confirmationSeconds":true})),
        &Value::Null,
    )
    .unwrap_err();
    assert_eq!(
        (error.code.as_str(), error.path.as_str()),
        ("invalid_parameter", "/params/confirmationSeconds")
    );
    let error = api::preflight_configuration("openfdd.ahu-ducthi", Some(&json!({})), &Value::Null)
        .unwrap_err();
    assert_eq!(error.code, "invalid_binding");
}
