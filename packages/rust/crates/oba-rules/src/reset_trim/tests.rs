//! Independent fixtures test the private native core without advertising catalog capability.
use super::*;
pub(super) fn response(text: &str) -> Value {
    let reset = ingress::parse(text)
        .ok()
        .is_some_and(|(request, _)| request["rule_id"] == "RESET-1");
    let id = if reset {
        "openfdd.reset-1"
    } else {
        "openfdd.trim-1"
    };
    let result = evaluate_admitted_request(id, text);
    result.unwrap_or_else(|error| error.envelope())
}
fn compare(actual: &Value, expected: &Value, context: &str) {
    match (actual, expected) {
        (Value::Number(a), Value::Number(b)) => assert_eq!(
            a.as_f64().unwrap().to_bits(),
            b.as_f64().unwrap().to_bits(),
            "{context}"
        ),
        (Value::Object(a), Value::Object(b)) => {
            assert_eq!(a.len(), b.len(), "{context}");
            for (key, value) in b {
                compare(
                    a.get(key).expect(context),
                    value,
                    &format!("{context}/{key}"),
                );
            }
        }
        (Value::Array(a), Value::Array(b)) => {
            assert_eq!(a.len(), b.len(), "{context}");
            for (i, (a, b)) in a.iter().zip(b).enumerate() {
                compare(a, b, &format!("{context}/{i}"));
            }
        }
        _ => assert_eq!(actual, expected, "{context}"),
    }
}
#[test]
fn exact_frozen_seventy_full_responses() {
    let requests: Vec<_> = include_str!("fixtures/requests.jsonl").lines().collect();
    let expectations: Vec<_> = include_str!("fixtures/expectations.jsonl")
        .lines()
        .collect();
    assert_eq!(requests.len(), 70);
    assert_eq!(expectations.len(), 70);
    for (request, expected) in requests.iter().zip(expectations) {
        let expected: Value = serde_json::from_str(expected).unwrap();
        compare(
            &response(request),
            &expected["expected"],
            expected["identity"].as_str().unwrap(),
        );
    }
}
#[test]
fn independent_api_and_transport_controls() {
    let controls: Vec<_> = include_str!("fixtures/controls.jsonl").lines().collect();
    let transport: Vec<_> = include_str!("fixtures/transport-controls.jsonl")
        .lines()
        .collect();
    assert_eq!(controls.len(), 160);
    assert_eq!(transport.len(), 14);
    for (cases, raw) in [(controls, false), (transport, true)] {
        for line in cases {
            let case: Value = serde_json::from_str(line).unwrap();
            let text = if raw {
                case["line"].as_str().unwrap().to_owned()
            } else {
                #[derive(serde::Deserialize)]
                struct RawCase {
                    request: Box<serde_json::value::RawValue>,
                }
                serde_json::from_str::<RawCase>(line)
                    .unwrap()
                    .request
                    .get()
                    .to_owned()
            };
            let before = text.clone();
            let actual = response(&text);
            compare(&actual, &case["expected"], case["name"].as_str().unwrap());
            assert_eq!(response(&text), actual);
            assert_eq!(text, before);
        }
    }
}
#[test]
fn separate_production_shape_pointer_overlay() {
    let request = json!({"profile_id":PROFILE_ID,"rule_id":"TRIM-1","poll_seconds":300,"parameters":{},"history":[]});
    for extra in [false, true] {
        let mut malformed = request.clone();
        if extra {
            malformed["extra/key"] = Value::Null;
        } else {
            malformed.as_object_mut().unwrap().remove("poll_seconds");
        }
        assert_eq!(
            response(&malformed.to_string()),
            json!({"error":{"code":"shape","path":""}})
        );
        let mut malformed = request.clone();
        let mut row =
            json!({"equipment_id":"a","timestamp_utc":"2000-01-01T00:00:00Z","values":{}});
        if extra {
            row["extra/key"] = Value::Null;
        } else {
            row.as_object_mut().unwrap().remove("timestamp_utc");
        }
        malformed["history"] = json!([row]);
        assert_eq!(
            response(&malformed.to_string()),
            json!({"error":{"code":"shape","path":"/history/0"}})
        );
    }
}
#[test]
fn public_availability_precedes_invalid_request() {
    for id in ["openfdd.reset-1", "openfdd.trim-1"] {
        assert_eq!(
            evaluate_request(id, "invalid").unwrap_err().code,
            "not_implemented"
        );
        assert_eq!(
            evaluate_request(id, "{}").unwrap_err().code,
            "not_implemented"
        );
        assert!(reject_generic(id)
            .unwrap_err()
            .starts_with("not_implemented"));
    }
    assert_eq!(
        evaluate_request("other", "invalid").unwrap_err().code,
        "unknown_rule"
    );
}
#[test]
fn selected_public_rule_is_owned() {
    let request = json!({"profile_id":PROFILE_ID,"rule_id":"TRIM-1","poll_seconds":300,"parameters":{},"history":[]}).to_string();
    assert_eq!(
        evaluate_admitted_request("openfdd.reset-1", &request)
            .unwrap_err()
            .path,
        "/rule_id"
    );
    assert!(evaluate_admitted_request("openfdd.trim-1", &request).is_ok());
}

#[test]
fn independent_production_peer_twenty_order_controls() {
    peer_cases(include_str!("fixtures/peer-adversarial.jsonl"), 20);
}
#[test]
fn independent_production_peer_six_ordinary_json_kind_controls() {
    peer_cases(include_str!("fixtures/peer-sentinel.jsonl"), 6);
}
fn peer_cases(fixtures: &str, count: usize) {
    let cases: Vec<_> = fixtures.lines().collect();
    assert_eq!(cases.len(), count);
    for line in cases {
        let case: Value = serde_json::from_str(line).unwrap();
        compare(
            &response(case["line"].as_str().unwrap()),
            &case["expected"],
            case["name"].as_str().unwrap(),
        );
    }
}
