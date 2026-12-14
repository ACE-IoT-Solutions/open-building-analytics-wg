//! Raw/valid/time projection and result serialization only. All verdict/stage/summary algebra is CDL.
use cdl_blocks::Registry;
use cdl_exec::{Program, Scalar};
use cdl_model::BlockKind;
use serde_json::{json, Value};
use std::{collections::BTreeMap, error::Error, fs, path::Path};
type Result<T> = std::result::Result<T, Box<dyn Error>>;
fn p(case: &Value, k: &str) -> f64 {
    case["params"][k].as_f64().unwrap()
}
fn gcd(mut a: i64, mut b: i64) -> i64 {
    while b != 0 {
        (a, b) = (b, a % b);
    }
    a.abs()
}
fn tick(t: f64) -> Result<i64> {
    let n = t * 1000.;
    if !n.is_finite() || n.fract() != 0. || n.abs() >= i64::MAX as f64 {
        return Err(
            "unsupported_profile: offset * 1000 must be an exact integer (no tolerance)".into(),
        );
    }
    let integer = n as i64;
    if integer as f64 / 1000. != t {
        return Err(
            "unsupported_profile: millisecond reconstruction changes source offset (no tolerance)"
                .into(),
        );
    }
    Ok(integer)
}
type Event = (f64, usize, bool);
const MAX_PROJECTION_ROWS: usize = 1_000_000;
const PROJECTION_LIMIT: &str =
    "unsupported_profile: projection work bound exceeds 1000000 timeline rows";
fn covered_interval(case: &Value, index: usize) -> bool {
    case["frames"]
        .as_array()
        .unwrap()
        .get(index + 1)
        .is_some_and(|next| {
            next["timestamp"].as_f64().unwrap()
                - case["frames"][index]["timestamp"].as_f64().unwrap()
                <= p(case, "maxGapSeconds")
        })
}
fn events(case: &Value) -> Result<(Vec<Event>, f64)> {
    let frames = case["frames"].as_array().unwrap();
    if frames.len() > MAX_PROJECTION_ROWS {
        return Err(PROJECTION_LIMIT.into());
    }
    let mut output = vec![];
    if frames.is_empty() {
        let period = if case["ruleId"] == "g36.mzvav.fc01" || case["generated"] == true {
            1.
        } else {
            p(case, "windowSeconds")
        };
        return Ok((output, period));
    }
    let large_windows = crate::generator::measurement::ring_windows(case);
    let ring = ["g36.mzvav.fc04", "oba.sensor.flatline"]
        .contains(&case["ruleId"].as_str().unwrap())
        || !large_windows.is_empty();
    let mut quantum = 0;
    let origin = frames[0]["timestamp"].as_f64().unwrap();
    for (i, row) in frames.iter().enumerate() {
        let now = row["timestamp"].as_f64().unwrap();
        if i > 0 && now <= frames[i - 1]["timestamp"].as_f64().unwrap() {
            return Err("Timestamps must strictly increase".into());
        }
        if output.len() == MAX_PROJECTION_ROWS {
            return Err(PROJECTION_LIMIT.into());
        }
        output.push((now, i, true));
        if ring {
            quantum = gcd(quantum, tick(now - origin)?);
        }
        if let Some(next) = frames.get(i + 1) {
            let end = next["timestamp"].as_f64().unwrap();
            if end - now > p(case, "maxGapSeconds") {
                continue;
            }
            if case["params"].get("testModeStartedAt").is_some() {
                let start = p(case, "testModeStartedAt");
                let mut deadlines = vec![];
                if start >= 0. {
                    deadlines.extend([start, start + p(case, "testModeDurationSeconds")]);
                }
                if let Some(change) = row["roles"]["zone_group_mode_last_changed_at"].as_f64() {
                    if change <= now {
                        deadlines.push(change + p(case, "modeDelaySeconds"));
                    }
                }
                for event in deadlines {
                    if event > now && event < end {
                        if output.len() == MAX_PROJECTION_ROWS {
                            return Err(PROJECTION_LIMIT.into());
                        }
                        output.push((event, i, false));
                        if ring {
                            quantum = gcd(quantum, tick(event - origin)?);
                        }
                    }
                }
            }
        }
    }
    output.sort_by(|a, b| a.0.total_cmp(&b.0));
    output.dedup_by(|a, b| a.0 == b.0);
    let period = if !ring {
        1.
    } else {
        let windows = if large_windows.is_empty() {
            vec![p(case, "windowSeconds")]
        } else {
            large_windows.clone()
        };
        for seconds in &windows {
            quantum = gcd(quantum, tick(*seconds)?);
        }
        let quantum = if quantum == 0 { 1000 } else { quantum };
        let largest = windows.iter().copied().fold(0., f64::max);
        let n = tick(largest)? / quantum;
        if n <= 0 || n > 4096 {
            return Err("Fixed profile requires1..4096window storage slots".into());
        }
        quantum as f64 / 1000.
    };
    // Storage grid rows do not commit assessments and never bridge an oversized original gap.
    if ring {
        let original = output.clone();
        // Bound the entire clock projection before any storage-row loop or allocation.
        // Minimum progress includes a conservative f64 addition-roundoff allowance.
        let mut projected = original.len();
        for pair in original.windows(2) {
            let (a, index, _) = pair[0];
            let b = pair[1].0;
            if !covered_interval(case, index) {
                continue;
            }
            let magnitude = a.abs().max(b.abs()).max(period).max(1.);
            let minimum_step = period - 2. * f64::EPSILON * magnitude;
            if minimum_step <= 0. {
                return Err(PROJECTION_LIMIT.into());
            }
            let bound = ((b - a) / minimum_step).ceil();
            if !bound.is_finite() || bound > MAX_PROJECTION_ROWS.saturating_sub(projected) as f64 {
                return Err(PROJECTION_LIMIT.into());
            }
            projected += bound as usize;
        }
        for pair in original.windows(2) {
            let (a, index, _) = pair[0];
            let (b, _, _) = pair[1];
            if !covered_interval(case, index) {
                continue;
            }
            let mut t = a + period;
            while t < b - 1e-8 {
                if output.len() == MAX_PROJECTION_ROWS {
                    return Err(PROJECTION_LIMIT.into());
                }
                output.push((t, index, false));
                t += period;
            }
        }
        output.sort_by(|a, b| a.0.total_cmp(&b.0));
        output.dedup_by(|a, b| a.0 == b.0);
    }
    Ok((output, period))
}
pub fn run(case: &Value, graph_directory: &Path) -> Result<Value> {
    let id = case["ruleId"].as_str().unwrap();
    if case["generated"] != true
        && !["g36.mzvav.fc01", "g36.mzvav.fc04", "oba.sensor.flatline"].contains(&id)
    {
        return Err(format!("not_implemented: no handwritten graph for {id}").into());
    }
    let (timeline, period) = events(case)?;
    let mut document = if case["generated"] == true {
        crate::generator::build(case, period)?
    } else {
        crate::pipeline::build(id, &case["params"], period)
    };
    crate::parameters::declare(&mut document, case);
    let diagnostics = cdl_model::validate(&document);
    if !diagnostics.is_empty() {
        return Err(format!("{diagnostics:?}").into());
    }
    for child in &document.library.classes[&document.root.class]
        .body
        .as_ref()
        .unwrap()
        .instances
    {
        assert_eq!(
            document.library.classes[&child.class].kind,
            BlockKind::Elementary
        );
    }
    let graph = cxf::to_json(&document).map_err(|e| format!("{e:?}"))?;
    fs::write(
        graph_directory.join(format!("{id}-{}.jsonld", case["caseId"].as_str().unwrap())),
        &graph,
    )?;
    let document = cxf::from_json(&graph, &cxf::core_library()).map_err(|e| format!("{e:?}"))?;
    assert!(cdl_model::validate(&document).is_empty());
    let document = crate::parameters::elaborate(&document)?;
    fs::write(
        graph_directory.join(format!(
            "{id}-{}.execution.jsonld",
            case["caseId"].as_str().unwrap()
        )),
        cxf::to_json(&document).map_err(|e| format!("{e:?}"))?,
    )?;
    let program = Program::compile(&document, &Registry::new(document.library.clone()))?;
    let mut state = program.instantiate();
    let frames = case["frames"].as_array().unwrap();
    let diagnostic_ports = crate::generator::diagnostics::ports(case);
    let mut diagnostics: BTreeMap<String, Vec<Value>> = diagnostic_ports
        .iter()
        .map(|(name, _, _)| (name.clone(), vec![]))
        .collect();
    let mut raw = vec![];
    let mut confirmed = vec![];
    let mut previous_time = timeline.first().map_or(0., |r| r.0);
    let mut previous_roles = if case["generated"] == true {
        frames
            .first()
            .and_then(|f| f["roles"].as_object())
            .cloned()
            .unwrap_or_default()
    } else {
        serde_json::Map::new()
    };
    let mut expanded = vec![];
    let mut measurement_origin = previous_time;
    let points = if timeline.is_empty() {
        vec![(0., 0, false)]
    } else {
        timeline
    };
    for (time, index, original) in points {
        let roles = frames.get(index).and_then(|f| f["roles"].as_object());
        let commit = !frames.is_empty() && (original || is_control_event(case, time, index));
        if commit {
            measurement_origin = time;
        }
        let mut inputs = BTreeMap::new();
        for connector in &document.library.classes[&document.root.class].inputs {
            let name = connector.name.as_str();
            let value = if name == "timestamp" {
                Scalar::Real(time)
            } else if name == "measurement_segment_timestamp" {
                Scalar::Real(measurement_origin)
            } else if name == "observation_timestamp" {
                Scalar::Real(
                    frames
                        .get(index)
                        .and_then(|f| f["timestamp"].as_f64())
                        .unwrap_or(0.),
                )
            } else if name == "elapsed_step" {
                Scalar::Real(time - previous_time)
            } else if name == "commit_observation" {
                Scalar::Boolean(false)
            } else if name == "have_rows" {
                Scalar::Boolean(!frames.is_empty())
            } else if let Some(role) = name.strip_prefix("held_valid_") {
                Scalar::Boolean(previous_roles.get(role).and_then(Value::as_f64).is_some())
            } else if let Some(role) = name.strip_prefix("held_") {
                Scalar::Real(
                    previous_roles
                        .get(role)
                        .and_then(Value::as_f64)
                        .unwrap_or(0.),
                )
            } else if let Some(role) = name.strip_prefix("valid_") {
                Scalar::Boolean(
                    roles
                        .and_then(|r| r.get(role))
                        .and_then(Value::as_f64)
                        .is_some(),
                )
            } else {
                Scalar::Real(
                    roles
                        .and_then(|r| r.get(name))
                        .and_then(Value::as_f64)
                        .unwrap_or(0.),
                )
            };
            inputs.insert(name.to_owned(), value);
        }
        for (name, value) in &inputs {
            state.set(&program.input(name)?, *value)?;
        }
        state.step(time - previous_time)?;
        // A grid-only row updates standard storage, never samples a predicate or its validity.
        if commit && !frames.is_empty() {
            state.set(&program.input("elapsed_step")?, Scalar::Real(0.))?;
            state.set(&program.input("commit_observation")?, Scalar::Boolean(true))?;
            state.step(0.)?;
        }
        let boolout = |n: &str| -> Result<bool> {
            let Scalar::Boolean(b) = state.get(&program.output(n)?)? else {
                unreachable!()
            };
            Ok(b)
        };
        let valid = boolout("raw_valid")?;
        let r = if valid {
            json!(boolout("raw")?)
        } else {
            Value::Null
        };
        let c = if valid {
            json!(boolout("confirmed")?)
        } else {
            Value::Null
        };
        let mut row_diagnostics = serde_json::Map::new();
        for (name, port, valid) in &diagnostic_ports {
            let good = match valid {
                Some(v) => boolout(v)?,
                None => true,
            };
            let value = if !good {
                Value::Null
            } else {
                match state.get(&program.output(port)?)? {
                    Scalar::Real(x) => json!(x),
                    Scalar::Boolean(x) => json!(if x { 1. } else { 0. }),
                    Scalar::Integer(x) => json!(x),
                }
            };
            if original {
                diagnostics.get_mut(name).unwrap().push(value.clone());
            }
            row_diagnostics.insert(name.clone(), value);
        }
        if original {
            raw.push(r.clone());
            confirmed.push(c.clone());
        }
        if commit {
            let mut stages = serde_json::Map::new();
            for name in [
                "provenRunning",
                "activationAge",
                "bankAge",
                "windowWarm",
                "startupReady",
                "testActive",
                "candidate",
                "confirmationAge",
                "processedPressure",
                "transitionCount",
                "pastRange",
            ] {
                if let Ok(handle) = program.output(name) {
                    let value = match state.get(&handle)? {
                        Scalar::Real(x) => json!(x),
                        Scalar::Boolean(x) => json!(x),
                        Scalar::Integer(x) => json!(x),
                    };
                    stages.insert(name.to_owned(), value);
                }
            }
            expanded.push(json!({"timestamp":time,"raw":r,"confirmed":c,"original":original,"graphStages":stages,"diagnostics":row_diagnostics}));
        }
        previous_time = time;
        previous_roles = roles.cloned().unwrap_or_default();
        if case["generated"] == true {
            state.set(
                &program.input("commit_observation")?,
                Scalar::Boolean(false),
            )?;
            for connector in &document.library.classes[&document.root.class].inputs {
                if let Some(role) = connector.name.strip_prefix("held_valid_") {
                    state.set(
                        &program.input(&connector.name)?,
                        Scalar::Boolean(previous_roles.get(role).and_then(Value::as_f64).is_some()),
                    )?;
                }
            }
            state.step(0.)?;
        }
    }
    let real = |n: &str| -> Result<f64> {
        let Scalar::Real(x) = state.get(&program.output(n)?)? else {
            unreachable!()
        };
        Ok(x)
    };
    let code = real("status_code")? as usize;
    let labels = [
        ("invalid", "invalid"),
        ("not_assessed", "no_data"),
        ("not_applicable", "equipment_off"),
        ("not_assessed", "no_active_time"),
        ("not_assessed", "no_coverage"),
        ("not_assessed", "insufficient_coverage"),
        ("pass", ""),
        ("fault", ""),
        ("not_applicable", "operating_state_not_applicable"),
    ];
    let (status, reason) = labels[code];
    Ok(
        json!({"raw":raw,"confirmed":confirmed,"diagnostics":diagnostics,"summary":{"status":status,"reason":if reason.is_empty(){Value::Null}else{json!(reason)},"activeSeconds":real("activeSeconds")?,"coveredSeconds":real("coveredSeconds")?,"faultSeconds":real("faultSeconds")?},"timeline":expanded}),
    )
}
fn is_control_event(case: &Value, time: f64, index: usize) -> bool {
    if case["params"].get("testModeStartedAt").is_none() {
        return false;
    }
    let start = p(case, "testModeStartedAt");
    if start >= 0. && (time == start || time == start + p(case, "testModeDurationSeconds")) {
        return true;
    }
    case["frames"][index]["roles"]["zone_group_mode_last_changed_at"]
        .as_f64()
        .is_some_and(|change| {
            change <= case["frames"][index]["timestamp"].as_f64().unwrap()
                && time == change + p(case, "modeDelaySeconds")
        })
}
pub fn compare(actual: &Value, expected: &Value, tolerance: f64) -> Vec<String> {
    let mut errors = vec![];
    for key in ["raw", "confirmed"] {
        if actual[key] != expected[key] {
            errors.push(format!(
                "{key}: actual{} expected{}",
                actual[key], expected[key]
            ));
        }
    }
    for key in ["status", "reason"] {
        if actual["summary"][key] != expected["summary"][key] {
            errors.push(format!(
                "summary.{key}: {} != {}",
                actual["summary"][key], expected["summary"][key]
            ));
        }
    }
    for key in ["activeSeconds", "coveredSeconds", "faultSeconds"] {
        if (actual["summary"][key].as_f64().unwrap() - expected["summary"][key].as_f64().unwrap())
            .abs()
            > tolerance
        {
            errors.push(format!(
                "summary.{key}: {} != {}",
                actual["summary"][key], expected["summary"][key]
            ));
        }
    }
    errors
}

#[cfg(test)]
mod tests {
    #[test]
    fn millisecond_admission_has_no_rounding_tolerance() {
        assert_eq!(super::tick(60.).unwrap(), 60_000);
        assert_eq!(super::tick(0.001).unwrap(), 1);
        // Binary offsets remain exactly representable at the canonical UTC epoch.
        assert!(super::tick(60. + 2_f64.powi(-22)).is_err());
        assert!(super::tick(60. - 2_f64.powi(-22)).is_err());
        assert!(super::tick(f64::NAN).is_err());
    }
    #[test]
    fn long_horizon_fine_clock_is_refused_before_grid_projection() {
        let case = serde_json::json!({"ruleId":"g36.mzvav.fc04", "params":{"windowSeconds":1,"maxGapSeconds":86400}, "frames":[{"timestamp":0},{"timestamp":0.001},{"timestamp":86400}]});
        // 1000 ring slots are legal, but the last interval needs about 86.4M rows.
        // events() preflights that count; this test never executes the huge grid.
        assert_eq!(
            super::events(&case).unwrap_err().to_string(),
            super::PROJECTION_LIMIT
        );
    }
}
