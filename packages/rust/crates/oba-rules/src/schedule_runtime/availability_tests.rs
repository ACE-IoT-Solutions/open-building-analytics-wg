use super::*;
#[test]
fn availability_precedes_poison_json() {
    for id in [
        "openfdd.sched-1",
        "openfdd.sched-247",
        "openfdd.sched-motor-offhrs",
        "openfdd.short-cycle",
    ] {
        let available = ensure_available(id).is_ok();
        let expected = if available {
            "request_shape"
        } else if crate::describe(id).is_ok() {
            "not_implemented"
        } else {
            "unknown_rule"
        };
        assert_eq!(evaluate_request(id, "{poison").unwrap_err().kind, expected);
        let generic = reject_generic(id).unwrap_err();
        if available {
            assert_eq!(
                generic,
                "batch_only: use schedule_runtime::evaluate_request with raw JSON"
            );
        } else {
            assert!(generic.contains(expected));
        }
        assert!(crate::RuleState::new(id, &crate::Params::new()).is_err());
    }
    assert_eq!(
        evaluate_request("absent.rule", "{poison").unwrap_err().kind,
        "unknown_rule"
    );
}
#[test]
fn ordinary_number_marker_remains_object() {
    assert!(transport::decode(r#"{"$serde_json::private::Number":"1"}"#)
        .unwrap()
        .is_object());
}

#[test]
fn metadata_binding_requires_exact_profile_and_selected_source() {
    let card = json!({"pipeline":{"scheduleRuntime":{"profileId":PROFILE,"sourceId":"SCHED-1"}}});
    assert!(validate_binding("openfdd.sched-1", &card).is_ok());
    for field in ["profileId", "sourceId"] {
        let mut bad = card.clone();
        bad["pipeline"]["scheduleRuntime"][field] = json!("unbound");
        assert_eq!(
            validate_binding("openfdd.sched-1", &bad).unwrap_err().kind,
            "profile"
        );
    }
    assert_eq!(
        validate_binding("openfdd.short-cycle", &card)
            .unwrap_err()
            .kind,
        "profile"
    );
    assert_eq!(
        validate_binding("missing.rule", &card).unwrap_err().kind,
        "rule"
    );
}

#[test]
fn source_failure_return_value_hides_private_diagnostics() {
    let error = public_error(Error::at(
        "source_execution",
        "/private",
        "private diagnostic",
    ));
    assert_eq!(error.path, "");
    assert_eq!(error.message, "Source execution failed.");
    assert_eq!(
        error.envelope(None)["error"],
        json!({"kind":"source_execution","path":"","message":"Source execution failed."})
    );
}
