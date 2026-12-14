use oba_rules::{
    stages::{self, FanProof, Operands, Plan, ProofSource, StageConfig, StateGate, WindowSpec},
    Inputs,
};
use serde_json::Value;
use std::{
    collections::BTreeMap,
    fs,
    path::{Path, PathBuf},
};

#[derive(Clone, Copy)]
enum Predicate {
    Positive(usize),
    AboveTarget(usize, usize),
    BothPositive(usize, usize),
}
impl Predicate {
    fn apply(self, values: &Operands<'_>) -> Option<bool> {
        match self {
            Self::Positive(role) => Some(values.processed[role]? > 0.),
            Self::AboveTarget(role, target) => {
                Some(values.processed[role]? > values.current[target]?)
            }
            Self::BothPositive(a, b) => {
                Some(values.processed[a]? > 0. && values.processed[b]? > 0.)
            }
        }
    }
}
fn root() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../../../../classifiers/g36-mzvav/stages")
}
fn load(path: &Path) -> Value {
    serde_json::from_str(&fs::read_to_string(path).unwrap()).unwrap()
}
fn alias(role: &str) -> &'static str {
    match role {
        "temperature" => "averagedTemperature",
        "temperature_a" => "averagedTemperatureA",
        "temperature_b" => "averagedTemperatureB",
        _ => panic!("Unapproved synthetic diagnostic alias: {role}"),
    }
}
fn compile(case: &Value) -> (Plan, Predicate) {
    let windows = if let Some(windows) = case["smoothingWindows"].as_array() {
        windows
            .iter()
            .map(|w| {
                let role = w["role"].as_str().unwrap();
                WindowSpec {
                    role: role.into(),
                    seconds: w["seconds"].as_f64().unwrap(),
                    diagnostic: alias(role).into(),
                }
            })
            .collect()
    } else {
        let role = case["smoothedRole"].as_str().unwrap();
        vec![WindowSpec {
            role: role.into(),
            seconds: case["windowSeconds"].as_f64().unwrap(),
            diagnostic: alias(role).into(),
        }]
    };
    let gate = case["allowedStates"].as_array().map(|states| StateGate {
        role: "operating_state".into(),
        allowed: states.iter().map(|s| s.as_u64().unwrap() as u8).collect(),
    });
    let config = StageConfig {
        startup: None,
        mode_change: None,
        test_mode: None,
        fan: FanProof {
            role: case["fanProof"]["column"].as_str().unwrap().into(),
            source: match case["fanProof"]["source"].as_str().unwrap() {
                "status" => ProofSource::Status,
                "command" => ProofSource::Command,
                _ => panic!("Unknown synthetic proof"),
            },
            threshold: case["fanProof"]["threshold"].as_f64().unwrap(),
        },
        windows,
        gate,
        current_required: case["currentRequiredRoles"]
            .as_array()
            .map(|a| a.iter().map(|s| s.as_str().unwrap().into()).collect())
            .unwrap_or_default(),
        max_gap_seconds: case["maxGapSeconds"].as_f64().unwrap(),
        confirmation_seconds: case["confirmationSeconds"].as_f64().unwrap(),
        coverage_floor: case["coverageFloor"].as_f64().unwrap(),
    };
    let plan = Plan::compile(config).unwrap();
    let predicate = match case["predicate"].as_str().unwrap() {
        "processed_temperature > 0" => Predicate::Positive(plan.index("temperature").unwrap()),
        "processed_temperature > target" => Predicate::AboveTarget(
            plan.index("temperature").unwrap(),
            plan.index("target").unwrap(),
        ),
        "processed_temperature_a > 0 AND processed_temperature_b > 0" => Predicate::BothPositive(
            plan.index("temperature_a").unwrap(),
            plan.index("temperature_b").unwrap(),
        ),
        other => panic!("Unapproved synthetic predicate: {other}"),
    };
    (plan, predicate)
}
fn csv(path: &Path) -> Inputs {
    let text = fs::read_to_string(path).unwrap();
    let mut lines = text.lines();
    let header: Vec<_> = lines.next().unwrap().split(',').collect();
    let mut inputs = Inputs {
        timestamps: vec![],
        columns: header[1..]
            .iter()
            .map(|s| (s.to_string(), vec![]))
            .collect(),
    };
    for line in lines {
        let cells: Vec<_> = line.split(',').collect();
        let timestamp = chrono::DateTime::parse_from_rfc3339(cells[0]).unwrap();
        assert_eq!(timestamp.offset().local_minus_utc(), 0);
        inputs.timestamps.push(
            timestamp.timestamp() as f64 + f64::from(timestamp.timestamp_subsec_nanos()) / 1e9,
        );
        for (name, cell) in header[1..].iter().zip(&cells[1..]) {
            inputs
                .columns
                .get_mut(*name)
                .unwrap()
                .push(cell.parse::<f64>().ok().filter(|v| v.is_finite()));
        }
    }
    inputs
}
fn rows(plan: &Plan, inputs: &Inputs) -> Vec<Vec<Option<f64>>> {
    (0..inputs.timestamps.len())
        .map(|index| {
            plan.roles()
                .iter()
                .map(|role| inputs.columns[role][index])
                .collect()
        })
        .collect()
}
#[test]
fn independent_hand_vectors_match_batch_and_every_streaming_chunk_boundary() {
    let mut paths: Vec<_> = fs::read_dir(root())
        .unwrap()
        .map(|p| p.unwrap().path())
        .filter(|p| p.join("case.json").exists())
        .collect();
    paths.sort();
    assert!(paths.len() >= 22);
    for path in paths {
        let case = load(&path.join("case.json"));
        let expected = load(&path.join("expected.json"));
        let input = csv(&path.join("input.csv"));
        let (plan, predicate) = compile(&case);
        let actual = stages::evaluate(plan.clone(), &input, move |o| predicate.apply(o)).unwrap();
        for (key, value) in expected.as_object().unwrap() {
            match key.as_str() {
                "raw" => assert_eq!(
                    actual.raw,
                    serde_json::from_value::<Vec<Option<bool>>>(value.clone()).unwrap(),
                    "{}",
                    path.display()
                ),
                "confirmed" => assert_eq!(
                    actual.confirmed,
                    serde_json::from_value::<Vec<Option<bool>>>(value.clone()).unwrap(),
                    "{}",
                    path.display()
                ),
                "summary" => assert_eq!(
                    actual.summary,
                    serde_json::from_value::<oba_rules::Summary>(value.clone()).unwrap(),
                    "{}",
                    path.display()
                ),
                "diagnostics" => assert_eq!(
                    actual.diagnostics,
                    serde_json::from_value::<BTreeMap<String, Vec<Option<f64>>>>(value.clone())
                        .unwrap(),
                    "{}",
                    path.display()
                ),
                other => panic!("Unexpected stage oracle field: {other}"),
            }
        }
        let observations = rows(&plan, &input);
        for split in 0..=observations.len() {
            let mut state = stages::State::new(plan.clone(), move |o| predicate.apply(o));
            for range in [0..split, split..observations.len()] {
                for index in range {
                    state
                        .step(input.timestamps[index], &observations[index])
                        .unwrap();
                }
            }
            assert_eq!(state.finish(), actual, "{} split{split}", path.display());
            assert_eq!(state.into_output(), actual);
        }
    }
}
fn simple_config() -> StageConfig {
    StageConfig {
        startup: None,
        mode_change: None,
        test_mode: None,
        fan: FanProof {
            role: "fan".into(),
            source: ProofSource::Status,
            threshold: 0.05,
        },
        windows: vec![WindowSpec {
            role: "temperature".into(),
            seconds: 60.,
            diagnostic: "averagedTemperature".into(),
        }],
        gate: None,
        current_required: vec![],
        max_gap_seconds: 120.,
        confirmation_seconds: 0.,
        coverage_floor: 0.,
    }
}
fn observations(plan: &Plan, fan: Option<f64>, temperature: Option<f64>) -> Vec<Option<f64>> {
    plan.roles()
        .iter()
        .map(|s| match s.as_str() {
            "fan" => fan,
            "temperature" => temperature,
            _ => panic!(),
        })
        .collect()
}
#[test]
fn snapshots_remain_owned_and_rejected_steps_do_not_mutate_the_fold() {
    let plan = Plan::compile(simple_config()).unwrap();
    let index = plan.index("temperature").unwrap();
    let row = observations(&plan, Some(1.), Some(10.));
    let mut state = stages::State::new(plan, move |o| Some(o.processed[index]? > 0.));
    state.step(0., &row).unwrap();
    state.step(60., &row).unwrap();
    let before = state.finish();
    assert!(state.step(60., &row).is_err());
    assert!(state.step(f64::NAN, &row).is_err());
    assert!(state.step(120., &[]).is_err());
    assert_eq!(state.finish(), before);
    state.step(120., &row).unwrap();
    assert_eq!(before.raw.len(), 2);
    assert_eq!(before.summary.fault_seconds, 0.);
    assert_eq!(state.finish().summary.fault_seconds, 60.);
}
#[test]
fn proof_unknown_and_off_reset_all_banks_and_gaps_are_strictly_bounded() {
    for invalid_proof in [None, Some(0.), Some(f64::NAN)] {
        let plan = Plan::compile(simple_config()).unwrap();
        let index = plan.index("temperature").unwrap();
        let running = observations(&plan, Some(1.), Some(10.));
        let interrupted = observations(&plan, invalid_proof, Some(10.));
        let mut state = stages::State::new(plan, move |o| Some(o.processed[index]? > 0.));
        state.step(0., &running).unwrap();
        state.step(60., &interrupted).unwrap();
        assert_eq!(state.step(120., &running).unwrap().raw, None);
        assert_eq!(state.step(180., &running).unwrap().raw, Some(true));
        assert_eq!(state.step(300., &running).unwrap().raw, Some(true));
        assert_eq!(state.step(421., &running).unwrap().raw, None);
    }
}
#[test]
fn plans_reject_invalid_bindings_and_batch_checks_extra_column_lengths() {
    let mut config = simple_config();
    config.mode_change = Some(stages::ModeChange {
        last_changed_role: "mode".into(),
        seconds: 60.,
    });
    config.windows[0].diagnostic = "modeSuppressed".into();
    assert!(Plan::compile(config).is_err());
    let mut config = simple_config();
    config.test_mode = Some(stages::TestMode {
        started_at: 0.,
        duration_seconds: 7201.,
    });
    assert!(Plan::compile(config).is_err());
    let mut config = simple_config();
    config.windows.push(config.windows[0].clone());
    assert!(Plan::compile(config).is_err());
    let mut config = simple_config();
    config.gate = Some(StateGate {
        role: "state".into(),
        allowed: vec![1, 1],
    });
    assert!(Plan::compile(config).is_err());
    let mut config = simple_config();
    config.fan.source = ProofSource::Command;
    config.fan.threshold = -1.;
    assert!(Plan::compile(config).is_err());
    let plan = Plan::compile(simple_config()).unwrap();
    assert!(plan.index("unbound").is_err());
    assert!(!plan.roles().iter().any(|s| s == "operating_state"));
    let inputs = Inputs {
        timestamps: vec![0.],
        columns: BTreeMap::from([
            ("fan".into(), vec![Some(0.)]),
            ("temperature".into(), vec![None]),
            ("extra".into(), vec![]),
        ]),
    };
    assert!(stages::evaluate(plan, &inputs, |_| Some(true)).is_err());
}

#[test]
fn native_kernels_reject_colliding_names_before_observations() {
    struct Named(&'static [&'static str]);
    impl stages::Kernel for Named {
        fn evaluate(&mut self, _: &Operands<'_>) -> Option<bool> {
            Some(true)
        }
        fn diagnostic_names(&self) -> &'static [&'static str] {
            self.0
        }
    }
    let plan = Plan::compile(simple_config()).unwrap();
    for names in [
        &["averagedTemperature"][..],
        &["modeSuppressed"][..],
        &["testModeActive"][..],
        &["extra", "extra"][..],
        &[""][..],
    ] {
        assert!(stages::State::with_kernel(plan.clone(), Named(names)).is_err());
    }
    assert!(stages::State::with_kernel(plan, Named(&["extra"])).is_ok());
}

#[test]
fn original_constructor_accepts_mutable_callbacks_without_extra_diagnostics() {
    let mut config = simple_config();
    config.windows[0].seconds = 0.;
    let plan = Plan::compile(config).unwrap();
    let row = observations(&plan, Some(1.), Some(2.));
    let mut calls = 0;
    {
        let mut state = stages::State::new(plan, |_: &Operands<'_>| {
            calls += 1;
            Some(true)
        });
        state.step(0., &row).unwrap();
        state.step(60., &row).unwrap();
        assert_eq!(state.finish().diagnostics.len(), 1);
    }
    assert_eq!(calls, 2);
}

#[test]
fn declared_fraction_eligibility_stays_true_when_fraction_arithmetic_is_unrepresentable() {
    use oba_rules::{rules::g36::mzvav::fc06::ThermalFraction, stages::Kernel};
    let mut config = simple_config();
    config.windows = vec![];
    config.current_required = [
        "mixed_air_temperature",
        "return_air_temperature",
        "outdoor_air_temperature_reference",
        "active_minimum_outdoor_air_volume_flow_rate_setpoint",
        "air_handling_unit_total_air_volume_flow_rate",
    ]
    .into_iter()
    .map(String::from)
    .collect();
    let plan = Plan::compile(config).unwrap();
    let mut current = vec![None; plan.roles().len()];
    for (name, value) in [
        ("mixed_air_temperature", 1e308),
        ("return_air_temperature", 20.),
        ("outdoor_air_temperature_reference", 10.),
        ("active_minimum_outdoor_air_volume_flow_rate_setpoint", 0.2),
        ("air_handling_unit_total_air_volume_flow_rate", 1.),
    ] {
        current[plan.index(name).unwrap()] = Some(value);
    }
    let mut kernel = ThermalFraction::new(&plan, 6., 30.).unwrap();
    let values = Operands {
        current: &current,
        processed: &current,
    };
    assert_eq!(kernel.evaluate(&values), None);
    assert_eq!(kernel.diagnostic_value(0), Some(10.));
    assert_eq!(kernel.diagnostic_value(1), None);
    assert_eq!(kernel.diagnostic_value(2), Some(20.));
    assert_eq!(kernel.diagnostic_value(3), Some(1.));
}
