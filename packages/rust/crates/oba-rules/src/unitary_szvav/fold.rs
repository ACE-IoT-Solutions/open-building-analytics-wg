//! Operational fold over original observations and real permitted control cuts.
use super::{
    admission::{self, Request, POLICY, TRANSPORT},
    arithmetic::{Cause, Number as N, Truth as T},
    bank::Bank,
    predicate::{self, Inputs},
    retention::expire_transitions,
    schema, state,
};
use serde_json::{json, Map, Value};
use std::collections::{BTreeMap, BTreeSet, VecDeque};
fn binary(value: Option<f64>) -> Option<bool> {
    match value {
        Some(0.) => Some(false),
        Some(1.) => Some(true),
        _ => None,
    }
}
fn reason(cause: Cause) -> &'static str {
    match cause {
        Cause::Arithmetic => "arithmetic_unavailable",
        Cause::Missing => "missing_required_input",
        Cause::Structural => "structural_branch_unavailable",
        Cause::Ineligible => "input_ineligible",
        Cause::Warmup => "measurement_warmup",
    }
}
fn truth(value: T) -> Option<bool> {
    match value {
        T::Known(v) => Some(v),
        T::Unknown(_) => None,
    }
}
fn rank(reason: &str) -> usize {
    [
        "unknown_proof",
        "unknown_context",
        "unknown_reportability",
        "arithmetic_unavailable",
        "missing_required_input",
        "structural_branch_unavailable",
        "input_ineligible",
        "mode_delay",
        "measurement_warmup",
        "transition_history_warmup",
    ]
    .iter()
    .position(|v| *v == reason)
    .unwrap_or(100)
}
fn number(value: Option<f64>) -> N {
    value.map(N::Known).unwrap_or(N::Unknown(Cause::Missing))
}
pub fn evaluate(id: &str, mut r: Request) -> Value {
    let def = admission::definition(id).unwrap();
    let condition = def["pipeline"]["unitary"]["condition"].as_u64().unwrap() as u8;
    let p = &r.parameters;
    let n = r.times.len();
    let mut banks: BTreeMap<_, _> = r
        .windows
        .keys()
        .map(|s| (s.clone(), Bank::default()))
        .collect();
    let mut means: Map<String, Value> = r
        .windows
        .keys()
        .map(|s| (s.clone(), Value::Array(Vec::new())))
        .collect();
    let mut raw_rows = Vec::new();
    let mut unsuppressed_rows = Vec::new();
    let mut confirmed_rows = Vec::new();
    let mut states = Vec::new();
    let mut raw_reasons = Vec::new();
    let mut suppression_rows = Vec::new();
    let mut counts = Vec::new();
    let mut held = Vec::new();
    let mut segments = Vec::new();
    let mut baseline = None;
    let mut previous_state = None;
    let mut transitions = VecDeque::<f64>::new();
    let mut streak = None;
    let mut active = 0.;
    let mut covered = 0.;
    let mut fault = 0.;
    let mut interval_reasons = BTreeSet::new();
    let mut any_off = false;
    let mut any_unsupported = false;
    for row in 0..n {
        let now = r.times[row] as f64 / 1_000_000.;
        let gap = row > 0 && r.times[row] - r.times[row - 1] != 60_000_000;
        let duration = if row + 1 < n && r.times[row + 1] - r.times[row] == 60_000_000 {
            60.
        } else {
            0.
        };
        held.push(json!(duration));
        let proof = binary(r.role_number("proof", row));
        let suppression = binary(r.role_number("suppression", row));
        let mode = r.role_number("mode", row).filter(|v| *v <= now);
        let (current_state, state_json) = state::derive(&r, row);
        states.push(state_json.clone());
        suppression_rows.push(json!(if r.structural { suppression } else { None }));
        if gap || proof != Some(true) {
            for bank in banks.values_mut() {
                bank.reset();
            }
            baseline = None;
            previous_state = None;
            transitions.clear();
            streak = None;
        }
        let running = proof == Some(true);
        if running {
            if let Some(state) = current_state {
                if baseline.is_none() {
                    baseline = Some(now);
                }
                if previous_state.is_some_and(|s| s != state) {
                    transitions.push_back(now);
                }
                previous_state = Some(state);
            } else {
                baseline = None;
                previous_state = None;
                transitions.clear();
            }
        }
        for (symbol, bank) in &mut banks {
            if r.role_number(symbol, row).is_none() {
                bank.reset();
            }
            bank.expire(now, r.windows[symbol]);
        }
        expire_transitions(&mut transitions, now);
        let mut cuts = vec![(0., "observation")];
        if duration > 0. && r.structural {
            let start = p["testModeStartedAt"];
            let end = start + p["testModeDurationSeconds"];
            for (t, event) in [
                (end, "test_end"),
                (start, "test_start"),
                (
                    mode.unwrap_or(f64::NAN) + p["modeDelaySeconds"],
                    "mode_expiry",
                ),
            ] {
                if event != "mode_expiry" && start < 0. {
                    continue;
                }
                let offset = t - now;
                if offset > 0. && offset < duration && offset.is_finite() {
                    cuts.push((offset, event));
                }
            }
            cuts.sort_by(|a, b| {
                a.0.total_cmp(&b.0)
                    .then_with(|| event_rank(a.1).cmp(&event_rank(b.1)))
            });
            cuts.dedup_by(|a, b| a.0 == b.0);
        }
        let mut original_count = None;
        for cut in 0..cuts.len() {
            let (offset, event) = cuts[cut];
            let at = now + offset;
            let end = cuts.get(cut + 1).map(|c| c.0).unwrap_or(duration);
            let seconds = end - offset;
            let mut inputs: Inputs = p.iter().map(|(k, v)| (k.clone(), N::Known(*v))).collect();
            let mut mean_json = Map::new();
            for (symbol, bank) in &banks {
                let current = r.role_number(symbol, row);
                let structural_missing =
                    condition == 6 && symbol == "M" && r.binding()["MATInstalled"] == false;
                let value = if !r.structural || structural_missing {
                    N::Unknown(Cause::Structural)
                } else if !running {
                    N::Unknown(Cause::Missing)
                } else {
                    bank.mean(at, r.windows[symbol], current)
                };
                let diagnostic = if !r.structural || structural_missing {
                    Some("structural_unavailable")
                } else if proof == Some(false) {
                    Some("proof_off")
                } else if proof.is_none() {
                    Some("unknown_proof")
                } else if current.is_none() {
                    Some("current_missing")
                } else {
                    match value {
                        N::Known(_) => None,
                        N::Unknown(Cause::Warmup)
                            if gap && offset == 0. && r.windows[symbol] > 0. =>
                        {
                            Some("gap")
                        }
                        N::Unknown(c) => Some(reason(c)),
                    }
                };
                let finite = match value {
                    N::Known(v) => Some(v),
                    _ => None,
                };
                mean_json.insert(
                    symbol.clone(),
                    json!({"value":finite,"ready":finite.is_some(),"reason":diagnostic}),
                );
                inputs.insert(format!("{symbol}mean"), value);
            }
            for (name, operand) in def["operands"].as_object().unwrap() {
                if operand["stage"] == "current" {
                    let symbol = operand["columnSymbol"].as_str().unwrap();
                    inputs.insert(name.clone(), number(r.role_number(symbol, row)));
                }
            }
            let count = if condition == 4
                && running
                && current_state.is_some()
                && baseline.is_some_and(|b| at - b >= 3600.)
            {
                Some(
                    transitions
                        .iter()
                        .filter(|t| **t > at - 3600. && **t <= at)
                        .count() as f64,
                )
            } else {
                None
            };
            if condition == 4 {
                inputs.insert(
                    "transitions".into(),
                    count.map(N::Known).unwrap_or(N::Unknown(Cause::Warmup)),
                );
            }
            if condition == 6 {
                fraction_inputs(&r, row, &mut inputs);
            }
            let applicable = current_state.is_some_and(|s| {
                def["allowedStates"]
                    .as_array()
                    .unwrap()
                    .iter()
                    .any(|v| v.as_u64() == Some(s as u64))
            });
            let test = p["testModeStartedAt"] >= 0.
                && at >= p["testModeStartedAt"]
                && at < p["testModeStartedAt"] + p["testModeDurationSeconds"];
            let mut raw_reason = if !r.structural {
                Some("structural_unavailable")
            } else if proof.is_none() {
                Some("unknown_proof")
            } else if !running {
                Some("equipment_off")
            } else if current_state.is_none() || mode.is_none() {
                Some("unknown_context")
            } else if !applicable {
                Some("operating_state_not_applicable")
            } else {
                None
            };
            let mut raw = None;
            if raw_reason.is_none() {
                let value = predicate::evaluate(condition, &inputs);
                let predicate_reason = match value {
                    T::Known(_) => None,
                    T::Unknown(Cause::Warmup) if condition == 4 => {
                        Some("transition_history_warmup")
                    }
                    T::Unknown(c) => Some(reason(c)),
                };
                let mode_delay = !test && mode.is_some_and(|m| at - m < p["modeDelaySeconds"]);
                raw_reason = match (predicate_reason, mode_delay) {
                    (Some(c), true) => Some(if rank(c) < rank("mode_delay") {
                        c
                    } else {
                        "mode_delay"
                    }),
                    (Some(c), false) => Some(c),
                    (None, true) => Some("mode_delay"),
                    (None, false) => None,
                };
                if raw_reason.is_none() {
                    raw = truth(value);
                }
            }
            let unsuppressed = match raw {
                Some(true) => {
                    let start = *streak.get_or_insert(at);
                    Some(at - start >= if test { 0. } else { p["alarmDelaySeconds"] })
                }
                Some(false) => {
                    streak = None;
                    Some(false)
                }
                None => {
                    streak = None;
                    None
                }
            };
            let confirmed = if suppression == Some(false) {
                unsuppressed
            } else {
                None
            };
            let segment_reason = if matches!(
                raw_reason,
                Some(
                    "structural_unavailable"
                        | "unknown_proof"
                        | "equipment_off"
                        | "unknown_context"
                        | "operating_state_not_applicable"
                )
            ) {
                raw_reason
            } else if suppression.is_none() {
                Some("unknown_reportability")
            } else if suppression == Some(true) {
                Some("operator_suppressed")
            } else {
                raw_reason
            };
            if cut == 0 {
                raw_rows.push(json!(raw));
                unsuppressed_rows.push(json!(unsuppressed));
                confirmed_rows.push(json!(confirmed));
                raw_reasons.push(json!(raw_reason));
                original_count = count;
                for (symbol, entry) in mean_json {
                    means
                        .get_mut(&symbol)
                        .unwrap()
                        .as_array_mut()
                        .unwrap()
                        .push(entry);
                }
            }
            if seconds > 0. && r.structural {
                let a = if running && (applicable || current_state.is_none()) {
                    seconds
                } else {
                    0.
                };
                let c = if a > 0. && suppression == Some(false) && raw.is_some() {
                    seconds
                } else {
                    0.
                };
                let f = if c > 0. && confirmed == Some(true) {
                    seconds
                } else {
                    0.
                };
                active += a;
                covered += c;
                fault += f;
                if let Some(reason) = segment_reason {
                    interval_reasons.insert(reason);
                }
                any_off |= proof == Some(false);
                any_unsupported |= running && current_state.is_some() && !applicable;
                segments.push(json!({"sourceRow":row,"startOffsetSeconds":offset,"endOffsetSeconds":end,"event":event,"state":state_json,"raw":raw,"unsuppressedConfirmed":unsuppressed,"confirmed":confirmed,"operatorSuppression":suppression,"reason":segment_reason,"activeSeconds":a,"coveredSeconds":c,"faultSeconds":f}));
                if running {
                    for (symbol, bank) in &mut banks {
                        bank.hold(at, now + end, r.role_number(symbol, row));
                    }
                }
            }
        }
        counts.push(json!(original_count));
    }
    let (status, summary_reason) = if !r.structural {
        ("not_applicable", Some("structural_unavailable"))
    } else if n == 0 {
        ("not_assessed", Some("no_data"))
    } else if fault > 0. {
        ("fault", None)
    } else if covered > 0. {
        if covered / active >= p["coverageFloor"] {
            ("pass", None)
        } else {
            ("not_assessed", Some("insufficient_coverage"))
        }
    } else if let Some(reason) = interval_reasons
        .iter()
        .filter(|s| rank(s) < 100)
        .min_by_key(|s| rank(s))
    {
        ("not_assessed", Some(*reason))
    } else if active > 0. && interval_reasons.contains("operator_suppressed") {
        ("not_assessed", Some("operator_suppressed"))
    } else if active > 0. {
        ("not_assessed", Some("no_coverage"))
    } else if any_unsupported {
        ("not_applicable", Some("operating_state_not_applicable"))
    } else if any_off {
        ("not_applicable", Some("equipment_off"))
    } else {
        ("not_assessed", Some("no_active_time"))
    };
    let result = Value::Object(Map::from_iter([
        ("policyId".into(), json!(POLICY)),
        ("raw".into(), Value::Array(raw_rows)),
        (
            "unsuppressedConfirmed".into(),
            Value::Array(unsuppressed_rows),
        ),
        ("confirmed".into(), Value::Array(confirmed_rows)),
        (
            "summary".into(),
            json!({"status":status,"reason":summary_reason,"activeSeconds":active,"coveredSeconds":covered,"faultSeconds":fault}),
        ),
    ]));
    let trace = Value::Object(Map::from_iter([
        ("timestampUtc".into(), r.document["timestampsUtc"].take()),
        ("state".into(), Value::Array(states)),
        ("processedMeans".into(), Value::Object(means)),
        ("transitionCount".into(), Value::Array(counts)),
        ("rawReason".into(), Value::Array(raw_reasons)),
        ("operatorSuppression".into(), Value::Array(suppression_rows)),
        ("heldSeconds".into(), Value::Array(held)),
        ("segments".into(), Value::Array(segments)),
    ]));
    Value::Object(Map::from_iter([
        ("transportId".into(), json!(TRANSPORT)),
        ("policyId".into(), json!(POLICY)),
        ("ruleId".into(), json!(id)),
        ("equipmentId".into(), r.document["equipmentId"].take()),
        ("result".into(), result),
        ("trace".into(), trace),
    ]))
}
fn event_rank(event: &str) -> usize {
    match event {
        "observation" => 0,
        "test_end" => 1,
        "test_start" => 2,
        _ => 3,
    }
}
fn fraction_inputs(r: &Request, row: usize, inputs: &mut Inputs) {
    let b = r.binding();
    let value = |role| number(r.role_number(role, row));
    let total = if b["totalFlow"]["source"] == "measured" {
        value("total")
    } else {
        let speed = value("speed");
        let max = b["totalFlow"]["MaxCoolSpeed"]
            .get("constant")
            .map(|v| number(schema::number(v)))
            .unwrap_or_else(|| value("maxSpeed"));
        let speed = domain(speed, |v| (0. ..=100.).contains(&v));
        let max = domain(max, |v| v > 0. && v <= 100.);
        predicate::linear_total(
            speed,
            number(schema::number(
                &b["totalFlow"]["designCoolingFlow"]["constant"],
            )),
            max,
        )
    };
    let minimum = domain(value("minimumDemand"), |v| v >= 0.);
    inputs.insert(
        "minimumOutdoorFraction".into(),
        predicate::flow_fraction(minimum, total),
    );
    let selected = if b["method"] == "thermalRatio" {
        predicate::thermal_fraction(value("M"), value("R"), value("O"))
    } else {
        predicate::flow_fraction(domain(value("outdoorFlow"), |v| v >= 0.), total)
    };
    inputs.insert("selectedOutdoorFraction".into(), selected);
}
fn domain(value: N, predicate: impl FnOnce(f64) -> bool) -> N {
    match value {
        N::Known(v) if !predicate(v) => N::Unknown(Cause::Ineligible),
        other => other,
    }
}
