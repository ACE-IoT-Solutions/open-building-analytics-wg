use super::expression::{lower, Context, Signal};
use crate::graph::Graph;
use cdl_blocks::Registry;
use cdl_exec::{Program, Scalar};
use serde_json::{json, Value};
use std::collections::BTreeMap;
fn evaluate(node: Value, a: f64, b: f64) -> (Scalar, bool) {
    let mut g = Graph::new("test");
    let mut current = BTreeMap::new();
    for name in ["a", "b"] {
        let value = g.input(name, false);
        let valid = g.bc(true);
        current.insert(
            name.into(),
            Signal {
                value,
                valid,
                boolean: false,
            },
        );
    }
    let ctx = Context {
        processed: current.clone(),
        current,
    };
    let signal = lower(&mut g, &node, &ctx).unwrap();
    g.output("value", &signal.value, signal.boolean);
    g.output("valid", &signal.valid, true);
    let doc = g.document();
    assert!(cdl_model::validate(&doc).is_empty());
    let wire = cxf::to_json(&doc).unwrap();
    let doc = cxf::from_json(&wire, &cxf::core_library()).unwrap();
    let p = Program::compile(&doc, &Registry::new(doc.library.clone())).unwrap();
    let mut state = p.instantiate();
    for (name, x) in [("a", a), ("b", b)] {
        state.set(&p.input(name).unwrap(), Scalar::Real(x)).unwrap();
    }
    state.step(0.).unwrap();
    let Scalar::Boolean(valid) = state.get(&p.output("valid").unwrap()).unwrap() else {
        panic!()
    };
    (state.get(&p.output("value").unwrap()).unwrap(), valid)
}
fn binary(op: &str) -> Value {
    json!({"op":op,"args":[{"role":"a"},{"role":"b"}]})
}
#[test]
fn arithmetic_overflow_is_unknown_without_executor_domain_failure() {
    for (op, a, b) in [
        ("sub", 1e308, -1e308),
        ("add", 1e308, 1e308),
        ("mul", 1e308, 2.),
        ("div", 1., 0.),
        ("div", 1e308, 1e-308),
    ] {
        let (_, valid) = evaluate(binary(op), a, b);
        assert!(!valid, "{op}");
    }
}
#[test]
fn finite_extremes_and_underflow_remain_known() {
    for (op, a, b) in [
        ("sub", 1e308, 1e308),
        ("add", 1e308, -1e308),
        ("div", 1e-308, 1e308),
        ("mul", f64::MAX, 1.),
    ] {
        let (_, valid) = evaluate(binary(op), a, b);
        assert!(valid, "{op}");
    }
}
#[test]
fn zero_denominator_does_not_hide_valid_false_or_tiny_denominator() {
    assert_eq!(
        evaluate(binary("eq"), 0., 0.),
        (Scalar::Boolean(true), true)
    );
    let (value, valid) = evaluate(binary("div"), 1e-308, 1e-308);
    assert_eq!((value, valid), (Scalar::Real(1.), true));
}
#[test]
fn sqrt_negative_domain_does_not_execute_invalid_input() {
    let (_, valid) = evaluate(json!({"op":"sqrt","args":[{"role":"a"}]}), -1., 0.);
    assert!(!valid);
}
#[test]
fn variadic_and_literal_boolean_are_lowered() {
    assert_eq!(
        evaluate(
            json!({"op":"add","args":[{"constant":1},{"constant":2},{"constant":3}]}),
            0.,
            0.
        ),
        (Scalar::Real(6.), true)
    );
    assert_eq!(
        evaluate(
            json!({"op":"and","args":[{"constant":true},{"constant":false}]}),
            0.,
            0.
        ),
        (Scalar::Boolean(false), true)
    );
}
fn card(expr: Value) -> Value {
    json!({"roles":{"required":[{"name":"t","unit":"°C"},{"name":"s","unit":"s"}]},"parameters":[],"logic":{"kind":"expression","expression":expr},"pipeline":{"smoothing":{"windows":[{"role":"t","secondsParameter":"w"}]}}})
}
#[test]
fn dimensional_and_stage_errors_fail_closed() {
    for expr in [
        json!({"op":"gt","args":[{"role":"t"},{"role":"s"}]}),
        json!({"op":"gt","args":[{"op":"mul","args":[{"role":"t"},{"role":"t"}]},{"role":"t"}]}),
        json!({"op":"gt","args":[{"role":"s","stage":"processed"},{"constant":0}]}),
    ] {
        assert!(super::typing::card(&card(expr)).is_err());
    }
}
#[test]
fn rss_dimensions_and_equal_dimension_ratio_pass() {
    let square = json!({"op":"mul","args":[{"role":"t"},{"role":"t"}]});
    let rss = json!({"op":"sqrt","args":[{"op":"add","args":[square.clone(),square]}]});
    assert!(super::typing::card(&card(json!({"op":"gt","args":[rss,{"role":"t"}]}))).is_ok());
    assert!(super::typing::card(&card(
        json!({"op":"gt","args":[{"op":"div","args":[{"role":"t"},{"role":"t"}]},{"constant":0}]})
    ))
    .is_ok());
}
#[test]
fn unsupported_temporal_operator_is_explicit() {
    let c = card(
        json!({"op":"gt","args":[{"op":"rollingStd","args":[{"role":"t"},{"constant":60}]},{"constant":0}]}),
    );
    assert_eq!(
        super::typing::card(&c).unwrap_err(),
        "unsupported_operator:rollingStd"
    );
}

#[test]
fn authored_decimal_ingress_keeps_correct_binary64_bits() {
    let value: Value = serde_json::from_str("-2.539813596748819e307").unwrap();
    assert_eq!(
        value.as_f64().unwrap().to_bits(),
        (-2.539813596748819e307_f64).to_bits()
    );
}
#[test]
fn max_finite_hundred_slot_mean_matches_preserved_hand_arithmetic() {
    let mut g = Graph::new("max-mean");
    let role = g.input("role", false);
    let held = g.input("held", false);
    g.input("measurement_segment_timestamp", false);
    let mean = super::measurement::mean(&mut g, &held, &role, "window", 100., 1., true).unwrap();
    g.output("mean", &mean, false);
    let mut doc = g.document();
    doc.root.assignments.clear();
    for child in &mut doc
        .library
        .classes
        .get_mut(&doc.root.class)
        .unwrap()
        .body
        .as_mut()
        .unwrap()
        .instances
    {
        for assignment in &mut child.assignments {
            if matches!(assignment.value, cdl_model::Value::Expr(_)) {
                assignment.value = cdl_model::Value::Real(100.);
            }
        }
    }
    let p = Program::compile(&doc, &Registry::new(doc.library.clone())).unwrap();
    let mut state = p.instantiate();
    for t in 0..=101 {
        for name in ["role", "held"] {
            state
                .set(&p.input(name).unwrap(), Scalar::Real(f64::MAX))
                .unwrap();
        }
        state
            .set(
                &p.input("measurement_segment_timestamp").unwrap(),
                Scalar::Real(t as f64),
            )
            .unwrap();
        state.step(if t == 0 { 0. } else { 1. }).unwrap();
        if t >= 100 {
            assert_eq!(
                state.get(&p.output("mean").unwrap()).unwrap(),
                Scalar::Real(f64::MAX)
            );
        }
    }
}

#[test]
fn unknown_rule_profile_fails_before_any_pipeline_guess() {
    let case = json!({"card":{"id":"new.family.rule"}});
    assert_eq!(
        super::build(&case, 60.).unwrap_err(),
        "unsupported_rule_profile:new.family.rule"
    );
}
