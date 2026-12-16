use super::*;
#[test]
fn complete_original75() {
    let index = read(draft().join("_generated/all-bound-index.json"));
    let cases = index["cases"].as_array().unwrap();
    assert_eq!(cases.len(), 75);
    let mut differences = Vec::new();
    for case in cases {
        let id = case["id"].as_str().unwrap();
        let folder = draft().join("_generated/all-bound").join(id);
        let bytes = fs::read(folder.join("request.json")).unwrap();
        let wanted = read(folder.join("expected.json"));
        let actual = run(RULE, &bytes, Some(&admission()));
        keep(id, &actual);
        match actual {
            Ok(output) if output.envelope == wanted && output.raw_request == bytes => (),
            other => differences.push(format!("{id}: {other:?}; wanted {wanted}")),
        }
    }
    assert!(differences.is_empty(), "{}", differences.join("\n"));
}
#[test]
fn independent_source26_branches() {
    let mut differences = Vec::new();
    for packet in ["branch-controls", "null-threshold-controls"] {
        let hand = read(draft().join(packet).join("_generated/hand.json"));
        for case in hand["cases"].as_array().unwrap() {
            let id = case["id"].as_str().unwrap();
            let source = &case["request"];
            let mut request = healthy();
            let rows = source["rows"].as_array().unwrap();
            request["timestampUtc"] =
                Value::Array(rows.iter().map(|r| r["timestamp_utc"].clone()).collect());
            for role in input::ROLES {
                request["columns"][role] =
                    Value::Array(rows.iter().map(|r| r[role].clone()).collect());
            }
            request["parameterization"] = serde_json::json!({"adapter":"source-tuner-v1","pollSeconds":source["pollSeconds"],"overrides":source["params"]});
            let actual = evaluate(&request);
            keep(id, &actual);
            let wanted = &case["expected"];
            let pass = if let Some(state) = wanted.get("sqlState").and_then(Value::as_str) {
                matches!(&actual, Err(error) if error.code == "source_execution_error" && error.path.is_empty() && error.sqlstate == Some(state))
            } else {
                matches!(&actual, Ok(output) if output.envelope["aggregate"] == *wanted)
            };
            if !pass {
                differences.push(format!("{id}: {actual:?}; wanted {wanted}"));
            }
        }
    }
    assert!(differences.is_empty(), "{}", differences.join("\n"));
}
#[test]
fn original_alias23_order_and_messages() {
    let path = repo().join("docs/evidence/oa1-alias-controls-20261216/_generated");
    let hand = read(path.join("hand.json"));
    let source = read(path.join("first-api/receipt.json"));
    for case in hand["cases"].as_array().unwrap() {
        let id = case["id"].as_str().unwrap();
        let fields: Vec<_> = case["orderedOverrides"]
            .as_array()
            .unwrap()
            .iter()
            .map(|pair| {
                format!(
                    "{}:{}",
                    serde_json::to_string(pair[0].as_str().unwrap()).unwrap(),
                    pair[1]
                )
            })
            .collect();
        // Do not use serde_json::Map here: original override insertion order is normative.
        let raw = format!(
            "{{\"adapter\":\"source-tuner-v1\",\"pollSeconds\":300,\"overrides\":{{{}}}}}",
            fields.join(",")
        );
        let parsed = json::parse(raw.as_bytes()).unwrap();
        let actual = parameters::prepare(&parsed);
        if let Some(value) = case["expected"]
            .get("requireRunProof")
            .and_then(Value::as_f64)
        {
            assert_eq!(actual.unwrap().require, value, "{id}");
        } else {
            let error = actual.err().unwrap();
            assert_eq!(error.code, "source_parameters", "{id}");
            let original = source["records"]
                .as_array()
                .unwrap()
                .iter()
                .find(|record| record["id"] == id)
                .unwrap();
            assert_eq!(
                error.message,
                original["observed"]["message"].as_str().unwrap(),
                "{id}"
            );
        }
    }
}
#[test]
fn independent_adapter4_literals() {
    let hand = read(draft().join("adapter-controls/_generated/hand.json"));
    for case in hand["cases"].as_array().unwrap() {
        let seconds = f64::from_bits(1) * case["secondsUnits"].as_f64().unwrap();
        let root = json::parse(format!("{{\"adapter\":\"canonical-v1\",\"values\":{{\"confirmationSeconds\":{seconds:?}}}}}").as_bytes()).unwrap();
        let output = parameters::prepare(&root).unwrap();
        assert_eq!(output.literal, case["renderedLiteral"].as_str().unwrap());
        assert_eq!(
            (seconds / 60.0).to_bits(),
            case["minutesUnits"].as_u64().unwrap()
        );
        assert_eq!(
            (seconds / 60.0 * 60.0).to_bits(),
            case["effectiveSecondsUnits"].as_u64().unwrap()
        );
    }
}
#[test]
fn frozen_depth7_and_ignored_huge_alias() {
    let hand = read(draft().join("depth-v2-controls/_generated/hand.json"));
    let expected = read(draft().join("_generated/initial-seven/healthy/expected.json"));
    for case in hand["cases"].as_array().unwrap() {
        let id = case["id"].as_str().unwrap();
        let bytes = fs::read(
            draft()
                .join("depth-v2-controls/_generated")
                .join(format!("{id}.json")),
        )
        .unwrap();
        let actual = run(RULE, &bytes, Some(&admission()));
        keep(id, &actual);
        if case["expected"]["accepted"] == true {
            assert_eq!(actual.unwrap().envelope, expected, "{id}");
        } else {
            assert_eq!(actual.err().unwrap().code, "strict_json", "{id}");
        }
    }
}
#[test]
fn original_ordinary14_formatter_boundaries() {
    let hand = read(draft().join("literal-controls/_generated/hand.json"));
    for case in hand["cases"].as_array().unwrap() {
        let value = case["value"].as_f64().unwrap();
        let actual = crate::openfdd_profile::literals::Literal::from_f64(value).unwrap();
        assert_eq!(
            actual.text,
            case["literal"].as_str().unwrap(),
            "{}",
            case["id"]
        );
    }
}
