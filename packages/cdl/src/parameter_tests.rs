use crate::{parameters, pipeline};
use cdl_blocks::Registry;
use cdl_exec::{Program, Scalar};
use cdl_model::{Assignment, Document, Meta, Value};
use serde_json::json;

fn semantic() -> Document {
    let card: serde_json::Value =
        serde_json::from_str(include_str!("../tests/fixtures/fc01-card-interface.json")).unwrap();
    let mut params = serde_json::Map::new();
    for p in card["parameters"].as_array().unwrap() {
        params.insert(p["name"].as_str().unwrap().into(), p["default"].clone());
    }
    params.insert("smoothingSeconds".into(), json!(0));
    params.insert("confirmationSeconds".into(), json!(0));
    let case = json!({"card":card,"params":params});
    let mut graph = pipeline::build("g36.mzvav.fc01", &case["params"], 1.);
    parameters::declare(&mut graph, &case);
    graph
}
fn bind(graph: &mut Document, name: &str, value: f64) {
    graph
        .root
        .assignments
        .iter_mut()
        .find(|p| p.name == name)
        .unwrap()
        .value = Value::Real(value);
}
fn raw(graph: &Document) -> bool {
    let encoded = cxf::to_json(graph).unwrap();
    let graph = cxf::from_json(&encoded, &cxf::core_library()).unwrap();
    let graph = parameters::elaborate(&graph).unwrap();
    let program = Program::compile(&graph, &Registry::new(graph.library.clone())).unwrap();
    let mut state = program.instantiate();
    for input in &graph.library.classes[&graph.root.class].inputs {
        let name = input.name.as_str();
        let value = if name.starts_with("valid_") || name == "have_rows" {
            Scalar::Boolean(true)
        } else if name == "commit_observation" {
            Scalar::Boolean(false)
        } else {
            Scalar::Real(match name {
                "timestamp" | "observation_timestamp" => 1_767_225_600.,
                "discharge_air_static_pressure" => 200.,
                "discharge_air_static_pressure_setpoint" => 250.,
                "supply_fan_speed_command" => 100.,
                "supply_fan_operating_status" => 1.,
                _ => 0.,
            })
        };
        state.set(&program.input(name).unwrap(), value).unwrap();
    }
    state.step(0.).unwrap();
    state
        .set(
            &program.input("commit_observation").unwrap(),
            Scalar::Boolean(true),
        )
        .unwrap();
    state.step(0.).unwrap();
    assert_eq!(
        state.get(&program.output("raw_valid").unwrap()).unwrap(),
        Scalar::Boolean(true)
    );
    let Scalar::Boolean(value) = state.get(&program.output("raw").unwrap()).unwrap() else {
        panic!("Boolean raw")
    };
    value
}
#[test]
fn root_binding_changes_actual_fc1_after_elaboration_and_compile() {
    let mut graph = semantic();
    assert!(raw(&graph)); // 200 < 250 - 25.
    bind(&mut graph, "pressureError", 100.);
    assert!(!raw(&graph)); // 200 < 250 - 100 is false.
    assert_eq!(
        graph.library.classes[&graph.root.class]
            .parameters
            .iter()
            .find(|p| p.name == "pressureError")
            .unwrap()
            .default,
        Some(Value::Real(25.))
    );
}
#[test]
fn unknown_binding_and_out_of_bounds_fail_closed() {
    let mut graph = semantic();
    graph.root.assignments.push(Assignment {
        name: "unknown".into(),
        value: Value::Real(1.),
        meta: Meta::default(),
    });
    assert_eq!(
        parameters::elaborate(&graph).unwrap_err(),
        "unknown_or_duplicate_parameter: unknown"
    );
    graph.root.assignments.pop();
    bind(&mut graph, "pressureError", -1.);
    assert_eq!(
        parameters::elaborate(&graph).unwrap_err(),
        "parameter_out_of_bounds: pressureError"
    );
}
#[test]
fn unknown_reference_fails_instead_of_guessing_scope() {
    let mut graph = semantic();
    graph
        .library
        .classes
        .get_mut(&graph.root.class)
        .unwrap()
        .body
        .as_mut()
        .unwrap()
        .instances[0]
        .assignments[0]
        .value = Value::Expr("rule.unknown".into());
    assert_eq!(
        parameters::elaborate(&graph).unwrap_err(),
        "unknown_parameter_reference: rule.unknown"
    );
}
#[test]
fn structural_and_event_parameters_require_consistent_rebuild() {
    for (name, value) in [
        ("smoothingSeconds", 60.),
        ("maxGapSeconds", 120.),
        ("modeDelaySeconds", 0.),
        ("testModeStartedAt", 0.),
        ("testModeDurationSeconds", 60.),
    ] {
        let mut graph = semantic();
        bind(&mut graph, name, value);
        assert_eq!(
            parameters::elaborate(&graph).unwrap_err(),
            format!("profile_requires_rebuild: {name}")
        );
    }
}
#[test]
fn root_connectors_and_card_default_parameters_have_qudt_units() {
    let graph = semantic();
    let class = &graph.library.classes[&graph.root.class];
    assert!(class
        .inputs
        .iter()
        .chain(&class.outputs)
        .all(|p| p.units.unit.is_some()));
    assert!(class.parameters.iter().all(|p| p.units.unit.is_some()));
    let pressure = class
        .inputs
        .iter()
        .find(|p| p.name == "discharge_air_static_pressure")
        .unwrap();
    assert_eq!(
        pressure.units.unit.as_deref(),
        Some("http://qudt.org/vocab/unit/PA")
    );
}
