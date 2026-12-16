use super::admit::{Request, P, T};
use serde_json::{json, Value};
use std::collections::{BTreeMap, BTreeSet};
#[derive(Default)]
struct Bank {
    history: Vec<(f64, f64, f64)>,
}
impl Bank {
    fn mean(&self, t: f64, w: f64, current: Option<f64>) -> Option<f64> {
        let c = current?;
        if w == 0. {
            return Some(c);
        }
        let left = t - w;
        let mut parts = vec![];
        let mut covered = 0.;
        for &(a, b, v) in &self.history {
            let dt = b.min(t) - a.max(left);
            if dt > 0. {
                parts.push((dt, v));
                covered += dt
            }
        }
        if covered < w {
            return None;
        }
        let scale = parts.iter().fold(0.0_f64, |m, (_, v)| m.max(v.abs()));
        if scale == 0. {
            return Some(0.);
        }
        let mut sum = 0.;
        if scale <= (f64::MAX / 2.) / w {
            for (dt, v) in parts {
                sum += v * dt
            }
            Some(sum / w)
        } else {
            for (dt, v) in parts {
                sum += (v / scale) * (dt / w)
            }
            Some(sum.clamp(-1., 1.) * scale)
        }
    }
}
fn number(v: &Value) -> Option<f64> {
    v.as_f64().filter(|v| v.is_finite())
}
fn bit(v: &Value) -> Option<bool> {
    match number(v) {
        Some(0.) => Some(false),
        Some(1.) => Some(true),
        _ => None,
    }
}
fn command(v: &Value) -> Option<f64> {
    number(v).filter(|x| *x >= 0. && *x <= 100.)
}
pub fn run(id: &str, k: usize, r: Request) -> Value {
    if !r.available {
        return super::projection::omitted(id, &r);
    }
    let v = &r.v;
    let b = &v["unitaryBinding"];
    let cols = &v["columns"];
    let p = &r.p;
    let n = r.times.len();
    let read = |c: &str, i: usize| cols[c].get(i).unwrap_or(&Value::Null);
    let pcol = b["proof"]["column"].as_str().unwrap();
    let scol = b["operatorSuppression"]["column"].as_str().unwrap();
    let mcol = b["servedGroups"]["latestModeChangedColumn"]
        .as_str()
        .unwrap();
    let mut banks: BTreeMap<String, Bank> =
        r.w.keys().map(|s| (s.clone(), Bank::default())).collect();
    let mut means: BTreeMap<String, Vec<Value>> = r.w.keys().map(|s| (s.clone(), vec![])).collect();
    let (
        mut raws,
        mut uns,
        mut conf,
        mut states,
        mut reasons,
        mut suppression,
        mut held,
        mut counts,
        mut segments,
    ) = (
        vec![],
        vec![],
        vec![],
        vec![],
        vec![],
        vec![],
        vec![],
        vec![],
        vec![],
    );
    let (mut streak, mut baseline, mut laststate): (Option<f64>, Option<f64>, Option<i32>) =
        (None, None, None);
    let mut changes: Vec<f64> = vec![];
    let (mut active, mut covered, mut fault) = (0., 0., 0.);
    let mut seen = BTreeSet::new();
    let mut reportable_seen = false;
    let mut suppressed_seen = false;
    for i in 0..n {
        let t = r.times[i] as f64 / 1e6;
        let gap = i > 0 && r.times[i] - r.times[i - 1] != 60_000_000;
        let dt = if i + 1 < n && r.times[i + 1] - r.times[i] == 60_000_000 {
            60.
        } else {
            0.
        };
        let proof = bit(read(pcol, i));
        let sup = bit(read(scol, i));
        if gap || proof != Some(true) {
            for bank in banks.values_mut() {
                bank.history.clear()
            }
            streak = None;
            baseline = None;
            laststate = None;
            changes.clear()
        }
        let mut bad_command = None;
        let mut cs = vec![];
        for coil in ["heating", "cooling"] {
            if b["coils"][coil]["installed"] == true {
                let c = b["coils"][coil]["commandColumn"].as_str().unwrap();
                let x = read(c, i);
                let q = command(x);
                if q.is_none() && bad_command.is_none() {
                    bad_command = Some(
                        if x.is_null()
                            && !r._numeric_tokens.iter().any(|(path, _, _)| {
                                path == &format!("/columns/{}/{i}", super::json::ptr(c))
                            })
                        {
                            "missing_command"
                        } else {
                            "invalid_command"
                        },
                    );
                }
                cs.push(q)
            } else {
                cs.push(Some(0.))
            }
        }
        let state = match (cs[0], cs[1]) {
            (Some(h), Some(c)) => Some(if h > 0. && c == 0. {
                1
            } else if h == 0. && c == 0. {
                2
            } else if h == 0. && c > 0. {
                3
            } else {
                4
            }),
            _ => None,
        };
        let sr = bad_command;
        let stateobj = json!({"state":state,"reason":sr});
        if proof == Some(true) {
            if let Some(s) = state {
                if baseline.is_none() {
                    baseline = Some(t)
                }
                if laststate.is_some_and(|q| q != s) {
                    changes.push(t)
                }
                laststate = Some(s)
            } else {
                baseline = None;
                laststate = None;
                changes.clear()
            }
        }
        let count = if k == 1 && baseline.is_some_and(|a| t - a >= 3600.) {
            Some(
                changes
                    .iter()
                    .filter(|a| **a > t - 3600. && **a <= t)
                    .count(),
            )
        } else {
            None
        };
        let mut mv = BTreeMap::new();

        let mut current_missing = false;
        for (sym, bank) in &mut banks {
            let current = number(read(sym, i));
            if current.is_none() {
                bank.history.clear();
                current_missing = true
            }
            let value = if proof == Some(true) {
                bank.mean(t, r.w[sym], current)
            } else {
                None
            };
            let reason = if proof == Some(false) {
                Some("proof_off")
            } else if proof.is_none() {
                Some("unknown_proof")
            } else if current.is_none() {
                Some("current_missing")
            } else if value.is_none() {
                Some(if gap { "gap" } else { "measurement_warmup" })
            } else {
                None
            };
            means
                .get_mut(sym)
                .unwrap()
                .push(json!({"value":value,"ready":value.is_some(),"reason":reason}));
            mv.insert(sym.clone(), value);
            if proof == Some(true) && dt > 0. {
                if let Some(x) = current {
                    bank.history.push((t, t + dt, x))
                }
            }
        }
        let mode = number(read(mcol, i)).filter(|m| *m <= t);
        let test_start = p["testModeStartedAt"];
        let test_end = test_start + p["testModeDurationSeconds"];
        let mut events = vec![(0., "observation")];
        if dt > 0. {
            for (at, label) in [
                (test_end, "test_end"),
                (test_start, "test_start"),
                (
                    mode.unwrap_or(f64::MAX) + p["modeDelaySeconds"],
                    "mode_expiry",
                ),
            ] {
                let off = at - t;
                if off > 0.
                    && off < 60.
                    && at.is_finite()
                    && (label == "mode_expiry" || test_start >= 0.)
                {
                    events.push((off, label))
                }
            }
        }
        events.sort_by(|a, b| a.0.total_cmp(&b.0));
        events.dedup_by(|a, b| a.0 == b.0);
        for e in 0..events.len() {
            let (off, event) = events[e];
            let now = t + off;
            let test = test_start >= 0. && now >= test_start && now < test_end;
            let applicable = state.is_some_and(|s| {
                k == 1 || (k == 2 && s == 1) || (k == 3 && s == 3) || (k >= 4 && s == 2)
            });
            if e > 0 {
                for (sym, bank) in &banks {
                    mv.insert(
                        sym.clone(),
                        if proof == Some(true) {
                            bank.mean(now, r.w[sym], number(read(sym, i)))
                        } else {
                            None
                        },
                    );
                }
            }
            let event_count = if k == 1 && baseline.is_some_and(|a| now - a >= 3600.) {
                Some(
                    changes
                        .iter()
                        .filter(|a| **a > now - 3600. && **a <= now)
                        .count(),
                )
            } else {
                None
            };
            let (mut raw, mut reason) = if proof.is_none() {
                (None, Some("unknown_proof"))
            } else if proof == Some(false) {
                (None, Some("equipment_off"))
            } else if state.is_none() || mode.is_none() {
                (None, Some("unknown_context"))
            } else if !applicable {
                (None, Some("operating_state_not_applicable"))
            } else {
                super::projection::predicate(
                    k,
                    p,
                    &mv,
                    &cs,
                    number(read("SP", i)),
                    current_missing,
                    event_count,
                )
            };
            if proof == Some(true)
                && state.is_some()
                && mode.is_some()
                && applicable
                && !test
                && now - mode.unwrap() < p["modeDelaySeconds"]
            {
                if !matches!(
                    reason,
                    Some("arithmetic_unavailable" | "missing_required_input")
                ) {
                    reason = Some("mode_delay");
                }
                raw = None;
            }
            let u = match raw {
                Some(true) => {
                    let start = *streak.get_or_insert(now);
                    Some(now - start >= if test { 0. } else { p["alarmDelaySeconds"] })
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
            let public = if sup == Some(false) { u } else { None };
            if e == 0 {
                raws.push(json!(raw));
                uns.push(json!(u));
                conf.push(json!(public));
                states.push(stateobj.clone());
                reasons.push(json!(reason));
                suppression.push(json!(sup));
                held.push(json!(dt));
                counts.push(json!(count));
            }
            if dt > 0. {
                let end = events.get(e + 1).map(|x| x.0).unwrap_or(60.);
                let length = end - off;
                let a = if proof == Some(true) && (applicable || state.is_none()) && r.available {
                    length
                } else {
                    0.
                };
                let c = if a > 0. && sup == Some(false) && raw.is_some() {
                    length
                } else {
                    0.
                };
                let f = if c > 0. && public == Some(true) {
                    length
                } else {
                    0.
                };
                active += a;
                covered += c;
                fault += f;
                let unresolved = if matches!(
                    reason,
                    Some(
                        "unknown_context"
                            | "unknown_proof"
                            | "equipment_off"
                            | "operating_state_not_applicable"
                    )
                ) {
                    reason
                } else if sup.is_none() && a > 0. {
                    Some("unknown_reportability")
                } else if sup == Some(true) && a > 0. {
                    Some("operator_suppressed")
                } else {
                    reason
                };
                if proof.is_none()
                    || a > 0.
                    || proof == Some(false)
                    || reason == Some("operating_state_not_applicable")
                {
                    if let Some(rr) = unresolved {
                        seen.insert(rr);
                    }
                }
                if a > 0. && state.is_some() {
                    if sup == Some(true) {
                        suppressed_seen = true
                    } else {
                        reportable_seen = true
                    }
                }
                segments.push(json!({"sourceRow":i,"startOffsetSeconds":off,"endOffsetSeconds":end,"event":event,"state":stateobj,"raw":raw,"unsuppressedConfirmed":u,"confirmed":public,"operatorSuppression":sup,"reason":unresolved,"activeSeconds":a,"coveredSeconds":c,"faultSeconds":f}));
            }
        }
    }
    let (status, reason) = if !r.available {
        ("not_applicable", Some("structural_unavailable"))
    } else if n == 0 {
        ("not_assessed", Some("no_data"))
    } else if fault > 0. {
        ("fault", None)
    } else if covered > 0. {
        if active == 0. || covered / active >= p["coverageFloor"] {
            ("pass", None)
        } else {
            ("not_assessed", Some("insufficient_coverage"))
        }
    } else {
        let precedence = [
            "unknown_proof",
            "unknown_context",
            "unknown_reportability",
            "arithmetic_unavailable",
            "missing_required_input",
            "structural_unavailable",
            "input_ineligible",
            "mode_delay",
            "measurement_warmup",
            "transition_history_warmup",
        ];
        let selected = precedence.into_iter().find(|s| seen.contains(s));
        if let Some(s) = selected {
            ("not_assessed", Some(s))
        } else if suppressed_seen && !reportable_seen {
            ("not_assessed", Some("operator_suppressed"))
        } else if active > 0. {
            ("not_assessed", Some("no_coverage"))
        } else if seen.contains("operating_state_not_applicable") {
            ("not_applicable", Some("operating_state_not_applicable"))
        } else if seen.contains("equipment_off") {
            ("not_applicable", Some("equipment_off"))
        } else {
            ("not_assessed", Some("no_active_time"))
        }
    };
    use super::wire::object;
    let summary = json!({"status":status,"reason":reason,"activeSeconds":active,"coveredSeconds":covered,"faultSeconds":fault});
    let result = object([
        ("policyId", Value::String(P.into())),
        ("raw", Value::Array(raws)),
        ("unsuppressedConfirmed", Value::Array(uns)),
        ("confirmed", Value::Array(conf)),
        ("summary", summary),
    ]);
    let means = Value::Object(
        means
            .into_iter()
            .map(|(key, values)| (key, Value::Array(values)))
            .collect(),
    );
    let trace = object([
        ("timestampUtc", v["timestampsUtc"].clone()),
        ("state", Value::Array(states)),
        ("processedMeans", means),
        ("transitionCount", Value::Array(counts)),
        ("rawReason", Value::Array(reasons)),
        ("operatorSuppression", Value::Array(suppression)),
        ("heldSeconds", Value::Array(held)),
        ("segments", Value::Array(segments)),
    ]);
    object([
        ("transportId", Value::String(T.into())),
        ("policyId", Value::String(P.into())),
        ("ruleId", Value::String(id.into())),
        ("equipmentId", v["equipmentId"].clone()),
        ("result", result),
        ("trace", trace),
    ])
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn bounded_integral() {
        let bank = Bank {
            history: vec![(0., 60., f64::MAX), (60., 120., f64::MAX)],
        };
        assert_eq!(bank.mean(120., 120., Some(1.)), Some(f64::MAX));
    }
    #[test]
    fn ordered_hand_mean() {
        let bank = Bank {
            history: vec![(0., 60., 10.), (60., 120., 20.)],
        };
        assert_eq!(bank.mean(120., 90., Some(99.)), Some(50. / 3.));
        assert_eq!(
            bank.mean(120., 0., Some(-0.)).unwrap().to_bits(),
            (-0.0_f64).to_bits()
        );
        assert_eq!(bank.mean(120., 90., None), None);
    }
    #[test]
    fn incomplete_coverage() {
        let bank = Bank {
            history: vec![(60., 120., 10.)],
        };
        assert_eq!(bank.mean(120., 120., Some(10.)), None);
    }
}
