use super::expression::{lower, Context, Signal};
use crate::graph::Graph;
use cdl_model::{Document, Value};
use serde_json::Value as Json;
use std::collections::BTreeMap;
fn param(p: &Json, k: &str) -> f64 {
    p[k].as_f64().unwrap()
}
pub fn build(case: &Json, period: f64) -> Result<Document, String> {
    let id = case["ruleId"].as_str().unwrap();
    let p = &case["params"];
    let mut operands = BTreeMap::new();
    let mut g = Graph::new(id);
    let time = g.input("timestamp", false);
    let origin = g.input("observation_timestamp", false);
    let dt = g.input("elapsed_step", false);
    let commit = g.input("commit_observation", true);
    let rows = g.input("have_rows", true);
    let zero = g.c(0.);
    let gap = g.parameter("maxGapSeconds");
    let gap_bad = g.gt(&dt, &gap);
    let interval_ok = g.not(&gap_bad);
    let names = if id.ends_with("fc01") {
        vec![
            "discharge_air_static_pressure",
            "discharge_air_static_pressure_setpoint",
            "supply_fan_speed_command",
            "supply_fan_operating_status",
            "zone_group_mode_last_changed_at",
        ]
    } else if id.ends_with("fc04") {
        vec![
            "operating_state",
            "supply_fan_operating_status",
            "zone_group_mode_last_changed_at",
        ]
    } else {
        vec!["sensor_value", "supply_fan_operating_status"]
    };
    let mut validity = vec![];
    for name in &names {
        g.input(name, false);
        let valid = g.input(&format!("valid_{name}"), true);
        operands.insert(
            name.to_string(),
            Signal {
                value: name.to_string(),
                valid: valid.clone(),
                boolean: false,
            },
        );
        validity.push(valid);
    }
    let proof_threshold = g.c(0.05);
    let on = g.gt("supply_fan_operating_status", &proof_threshold);
    let proof = g.and(&on, "valid_supply_fan_operating_status");
    let activation = g.and(&proof, &interval_ok);
    let age = g.elapsed(&activation);
    let hold = g.parameter("holdoffSeconds");
    let startup = g.ge(&age, &hold);
    if id.ends_with("fc04") {
        let mut members = vec![];
        for n in 1..=5 {
            let k = g.c(n as f64);
            let d = g.bin("Reals.Subtract", "operating_state", &k);
            let a = g.unary("Reals.Abs", &d, &[]);
            members.push(g.le(&a, &zero));
        }
        let domain = members[1..]
            .iter()
            .fold(members[0].clone(), |a, b| g.or(&a, b));
        validity.push(domain);
    }
    if !id.ends_with("flatline") {
        let not_future = g.le("zone_group_mode_last_changed_at", &origin);
        validity.push(not_future.clone());
        let mode_valid = g.and("valid_zone_group_mode_last_changed_at", &not_future);
        g.output("modeSuppressedValid", &mode_valid, true);
    }
    validity.push(proof.clone());
    let current = g.all(&validity);
    g.output("legacyCurrentValid", &current, true);
    let original_operands = operands.clone();
    let bank_valid = g.and(&current, &interval_ok);
    let bank_age = g.elapsed(&bank_valid);
    let window = if id.ends_with("fc01") {
        param(p, "smoothingSeconds")
    } else {
        param(p, "windowSeconds")
    };
    let w = g.parameter(if id.ends_with("fc01") {
        "smoothingSeconds"
    } else {
        "windowSeconds"
    });
    let warm = g.ge(&bank_age, &w);
    let mean_valid = g.and(&current, &warm);
    g.output("legacyMeanValid", &mean_valid, true);
    let candidate = if id.ends_with("fc01") {
        let pressure = if window == 0. {
            "discharge_air_static_pressure".into()
        } else {
            let held = g.input("held_discharge_air_static_pressure", false);
            g.unary(
                "Reals.MovingAverage",
                &held,
                &[("delta", Value::Expr("rule.smoothingSeconds".into()))],
            )
        };
        g.output("processedPressure", &pressure, false);
        operands
            .get_mut("discharge_air_static_pressure")
            .unwrap()
            .value = pressure.clone();
        let eps = g.parameter("pressureError");
        let target = g.bin(
            "Reals.Subtract",
            "discharge_air_static_pressure_setpoint",
            &eps,
        );
        let low = g.lt(&pressure, &target);
        let full_load = g.parameter("fullLoadThreshold");
        let fan_error = g.parameter("fanSpeedError");
        let threshold = g.bin("Reals.Subtract", &full_load, &fan_error);
        let full = g.ge("supply_fan_speed_command", &threshold);
        g.and(&low, &full)
    } else if id.ends_with("fc04") {
        let previous = g.delay("operating_state", period);
        let delta = g.bin("Reals.Subtract", "operating_state", &previous);
        let abs = g.unary("Reals.Abs", &delta, &[]);
        let changed = g.gt(&abs, &zero);
        let first = g.c(period);
        let seen = g.ge(&bank_age, &first);
        let changed = g.and(&changed, &seen);
        let mut event = g.real(&changed);
        let mut count = event.clone();
        for _ in 1..(window / period).round() as usize {
            event = g.delay(&event, period);
            count = g.bin("Reals.Add", &count, &event);
        }
        g.output("transitionCount", &count, false);
        operands.insert(
            "countTransitions".into(),
            Signal {
                value: count.clone(),
                valid: warm.clone(),
                boolean: false,
            },
        );
        let max = g.parameter("maxTransitions");
        g.gt(&count, &max)
    } else {
        let mut value = g.delay("sensor_value", period);
        let mut low = value.clone();
        let mut high = value.clone();
        for _ in 1..(window / period).round() as usize {
            value = g.delay(&value, period);
            low = g.bin("Reals.Min", &low, &value);
            high = g.bin("Reals.Max", &high, &value);
        }
        let range = g.bin("Reals.Subtract", &high, &low);
        g.output("pastRange", &range, false);
        operands.insert(
            "rollingRange".into(),
            Signal {
                value: range.clone(),
                valid: warm.clone(),
                boolean: false,
            },
        );
        let tolerance = g.parameter("rangeTolerance");
        g.le(&range, &tolerance)
    };
    // Temporal adapters above supply graph signals; the verdict expression itself is S4-lowered.
    let _handwritten_candidate = candidate;
    let ctx = Context {
        current: original_operands.clone(),
        processed: operands,
    };
    let candidate = lower(&mut g, &case["card"]["logic"]["expression"], &ctx)?;
    if id.ends_with("fc01") {
        let instant_ctx = Context {
            current: original_operands.clone(),
            processed: original_operands,
        };
        let instant = lower(&mut g, &case["card"]["logic"]["expression"], &instant_ctx)?;
        g.output("rawInstant", &instant.value, true);
    }
    if !candidate.boolean {
        return Err("nonboolean_fault_expression".into());
    }
    let mut ready = vec![current, warm.clone(), startup.clone(), candidate.valid];
    let test = if id.ends_with("flatline") {
        g.bc(false)
    } else {
        let start = g.parameter("testModeStartedAt");
        let duration = g.parameter("testModeDurationSeconds");
        let end = g.bin("Reals.Add", &start, &duration);
        let enabled = g.ge(&start, &zero);
        let started = g.ge(&time, &start);
        let before_end = g.lt(&time, &end);
        let test = g.all(&[enabled, started, before_end]);
        let since = g.bin("Reals.Subtract", &time, "zone_group_mode_last_changed_at");
        let mode_delay = g.parameter("modeDelaySeconds");
        let mode_ok = g.ge(&since, &mode_delay);
        let suppressed = g.not(&mode_ok);
        g.output("modeSuppressed", &suppressed, true);
        ready.push(g.or(&mode_ok, &test));
        test
    };
    let ready = g.all(&ready);
    let raw = g.and(&candidate.value, &ready);
    let held_valid = g.sample_bool(&ready, &commit);
    let held_raw = g.sample_bool(&raw, &commit);
    let streak = g.all(&[held_raw.clone(), held_valid.clone(), interval_ok.clone()]);
    let streak_age = g.elapsed(&streak);
    let delay = g.parameter("confirmationSeconds");
    let confirmed_delay = g.ge(&streak_age, &delay);
    let bypass = g.or(&test, &confirmed_delay);
    let confirmed = g.and(&streak, &bypass);
    g.output("provenRunning", &proof, true);
    g.output("activationAge", &age, false);
    g.output("bankAge", &bank_age, false);
    g.output("windowWarm", &warm, true);
    g.output("startupReady", &startup, true);
    g.output("testActive", &test, true);
    g.output("candidate", &candidate.value, true);
    g.output("confirmationAge", &streak_age, false);
    g.output("raw", &held_raw, true);
    g.output("raw_valid", &held_valid, true);
    g.output("confirmed", &confirmed, true);
    g.output("confirmed_valid", &held_valid, true);
    crate::summary::attach(
        &mut g,
        crate::summary::Signals {
            proof: &proof,
            valid: &held_valid,
            confirmed: &confirmed,
            eligible: &interval_ok,
            commit: &commit,
            rows: &rows,
        },
        p,
    );
    Ok(g.document())
}
