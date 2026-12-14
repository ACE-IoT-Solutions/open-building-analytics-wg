use super::expression::{lower, Context, Signal};
use crate::graph::Graph;
use cdl_model::Document;
use serde_json::Value as Json;
use std::collections::BTreeMap;

pub fn build(case: &Json, period: f64) -> Result<Document, String> {
    let card = &case["card"];
    let p = &case["params"];
    let pipe = &card["pipeline"];
    if pipe["smoothing"]["windows"].is_null() {
        return Err(
            "unsupported_generated_pipeline: legacy pipeline requires temporal-operator lowering"
                .into(),
        );
    }
    let mut g = Graph::new(card["id"].as_str().ok_or("missing_card_id")?);
    let time = g.input("timestamp", false);
    let origin = g.input("observation_timestamp", false);
    g.input("measurement_segment_timestamp", false);
    let dt = g.input("elapsed_step", false);
    let commit = g.input("commit_observation", true);
    let rows = g.input("have_rows", true);
    let zero = g.c(0.);
    let gap = g.parameter("maxGapSeconds");
    let bad = g.gt(&dt, &gap);
    let interval = g.not(&bad);
    let mut current = BTreeMap::new();
    for r in card["roles"]["required"]
        .as_array()
        .ok_or("missing_roles")?
    {
        let name = r["name"].as_str().ok_or("missing_role_name")?;
        let value = g.input(name, false);
        let valid = g.input(&format!("valid_{name}"), true);
        current.insert(
            name.to_owned(),
            Signal {
                value,
                valid,
                boolean: false,
            },
        );
    }
    let proof_role = pipe["runProof"]["statusRole"]
        .as_str()
        .ok_or("unsupported_run_proof")?;
    let threshold = g.c(pipe["runProof"]["threshold"]
        .as_f64()
        .ok_or("missing_proof_threshold")?);
    let on = g.gt(&current[proof_role].value, &threshold);
    let proof = g.and(&on, &current[proof_role].valid);
    let activation = g.and(&proof, &interval);
    let age = g.elapsed(&activation);
    let hold = g.parameter("holdoffSeconds");
    let startup = g.ge(&age, &hold);
    let mut processed = current.clone();
    let mut warms = vec![];
    for w in pipe["smoothing"]["windows"].as_array().unwrap() {
        let role = w["role"].as_str().ok_or("missing_window_role")?;
        let param = w["secondsParameter"]
            .as_str()
            .ok_or("missing_window_parameter")?;
        let seconds = p[param].as_f64().ok_or("missing_window_binding")?;
        if seconds == 0. {
            g.output(&format!("processed_{role}"), &current[role].value, false);
            let valid = g.and(&current[role].valid, &proof);
            g.output(&format!("processed_valid_{role}"), &valid, true);
            continue;
        }
        let held = g.input(&format!("held_{role}"), false);
        let held_valid = g.input(&format!("held_valid_{role}"), true);
        let bank_valid = g.all(&[held_valid, proof.clone(), interval.clone()]);
        let bank_age = g.elapsed(&bank_valid);
        let duration = g.parameter(param);
        let warm = g.ge(&bank_age, &duration);
        let value = super::measurement::mean(
            &mut g,
            &held,
            role,
            param,
            seconds,
            period,
            super::measurement::large_role(case, role, seconds),
        )?;
        g.output(&format!("processed_{role}"), &value, false);
        g.output(&format!("processed_valid_{role}"), &warm, true);
        processed.insert(
            role.into(),
            Signal {
                value,
                valid: warm.clone(),
                boolean: false,
            },
        );
        warms.push(warm);
    }
    let mut known = g.bc(true);
    let mut supported = g.bc(true);
    if let Some(role) = pipe["operatingStateGate"]["role"].as_str() {
        let state = &current[role];
        let mut domain = vec![];
        let mut allowed = vec![];
        for n in 1..=5 {
            let k = g.c(n as f64);
            let lo = g.ge(&state.value, &k);
            let hi = g.le(&state.value, &k);
            let eq = g.and(&lo, &hi);
            if pipe["operatingStateGate"]["allowedStates"]
                .as_array()
                .unwrap()
                .iter()
                .any(|v| v.as_i64() == Some(n))
            {
                allowed.push(eq.clone());
            }
            domain.push(eq);
        }
        let domain = domain[1..]
            .iter()
            .fold(domain[0].clone(), |a, b| g.or(&a, b));
        known = g.and(&domain, &state.valid);
        supported = allowed[1..]
            .iter()
            .fold(allowed[0].clone(), |a, b| g.or(&a, b));
        supported = g.and(&supported, &known);
    }
    let unsupported = g.not(&supported);
    let unsupported = g.all(&[proof.clone(), known, unsupported]);
    let not_unsupported = g.not(&unsupported);
    let active = g.and(&proof, &not_unsupported);
    let ctx = Context {
        current: current.clone(),
        processed,
    };
    let candidate = lower(&mut g, &card["logic"]["expression"], &ctx)?;
    if !candidate.boolean {
        return Err("nonboolean_fault_expression".into());
    }
    let mode = &current["zone_group_mode_last_changed_at"];
    let not_future = g.le(&mode.value, &origin);
    let mode_valid = g.and(&not_future, &mode.valid);
    let start = g.parameter("testModeStartedAt");
    let duration = g.parameter("testModeDurationSeconds");
    let end = g.bin("Reals.Add", &start, &duration);
    let enabled = g.ge(&start, &zero);
    let started = g.ge(&time, &start);
    let before = g.lt(&time, &end);
    let test = g.all(&[enabled, started, before]);
    let since = g.bin("Reals.Subtract", &time, &mode.value);
    let delay = g.parameter("modeDelaySeconds");
    let ordinary = g.ge(&since, &delay);
    let mode_ready = g.or(&ordinary, &test);
    let mut required = current
        .values()
        .map(|s| s.valid.clone())
        .collect::<Vec<_>>();
    required.extend([
        proof.clone(),
        supported,
        startup,
        mode_valid.clone(),
        mode_ready,
    ]);
    required.extend(warms);
    let basic = g.all(&required);
    super::diagnostics::extra(&mut g, card, &ctx, &basic)?;
    required.push(candidate.valid);
    if !pipe["inputEligibility"].is_null() {
        let qa = lower(&mut g, &pipe["inputEligibility"], &ctx)?;
        if !qa.boolean {
            return Err("nonboolean_input_eligibility".into());
        }
        required.extend([qa.value, qa.valid]);
    }
    let suppressed = g.not(&ordinary);
    g.output("modeSuppressed", &suppressed, true);
    g.output("modeSuppressedValid", &mode_valid, true);
    let ready = g.all(&required);
    let raw = g.and(&ready, &candidate.value);
    let valid = g.sample_bool(&ready, &commit);
    let raw = g.sample_bool(&raw, &commit);
    let streak = g.all(&[valid.clone(), raw.clone(), interval.clone()]);
    let age = g.elapsed(&streak);
    let confirm = g.parameter("confirmationSeconds");
    let elapsed = g.ge(&age, &confirm);
    let bypass = g.or(&elapsed, &test);
    let confirmed = g.and(&streak, &bypass);
    for (n, s) in [
        ("raw", &raw),
        ("raw_valid", &valid),
        ("confirmed", &confirmed),
        ("confirmed_valid", &valid),
        ("provenRunning", &proof),
        ("testActive", &test),
        ("stateUnsupported", &unsupported),
    ] {
        g.output(n, s, true);
    }
    super::summary::attach(
        &mut g,
        &active,
        &unsupported,
        &proof,
        &valid,
        &confirmed,
        &interval,
        &commit,
        &rows,
    );
    Ok(g.document())
}
