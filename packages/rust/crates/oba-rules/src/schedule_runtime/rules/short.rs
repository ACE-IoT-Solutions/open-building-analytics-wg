use super::*;
struct Sample {
    index: usize,
    cls: u8,
    u: f64,
    hold: i64,
    brk: bool,
    off_next: bool,
    coarse: bool,
    start: bool,
    short: bool,
}
struct Cycle {
    end: usize,
    seen_start: bool,
    seen_stop: bool,
    on: f64,
}
pub(super) fn evaluate(r: &Request<'_>) -> Result<Value> {
    let n = r.times.len();
    let physical = physical(r);
    let roles = [
        "boiler_operating_status",
        "compressor_operating_status",
        "chiller_operating_status",
        "chiller_electric_current",
        "chiller_electric_power",
    ];
    let candidates: Vec<Vec<Option<f64>>> = roles
        .iter()
        .enumerate()
        .map(|(k, role)| {
            (0..n)
                .map(|i| {
                    get(r, role, i).map(|v| {
                        if k == 3 {
                            f64::from(v > 5.0)
                        } else if k == 4 {
                            f64::from(v > 1.0)
                        } else {
                            v
                        }
                    })
                })
                .collect()
        })
        .collect();
    let chosen = candidates
        .iter()
        .position(|a| a.iter().flatten().any(|v| *v > 0.05))
        .or_else(|| {
            candidates
                .iter()
                .position(|a| a.iter().any(Option::is_some))
        });
    let mut samples = vec![];
    if let Some(k) = chosen {
        let valid: Vec<_> = candidates[k]
            .iter()
            .enumerate()
            .filter_map(|(i, v)| v.map(|v| (i, v)))
            .collect();
        for (j, (i, v)) in valid.iter().enumerate() {
            let back = if j > 0 {
                Some(r.times[*i] - r.times[valid[j - 1].0])
            } else {
                None
            };
            let forward = valid.get(j + 1).map(|(i2, _)| r.times[*i2] - r.times[*i]);
            let next_off = valid.get(j + 1).is_some_and(|(_, v)| *v <= 0.05);
            samples.push(Sample {
                index: *i,
                cls: if *v <= 0.05 {
                    0
                } else if *v >= 0.95 {
                    2
                } else {
                    1
                },
                u: v.clamp(0.0, 1.0),
                hold: forward.filter(|d| *d > 0 && *d <= HOUR).unwrap_or(0),
                brk: back.is_none_or(|d| d > HOUR),
                off_next: next_off && forward.is_some_and(|d| d <= HOUR),
                coarse: forward.is_some_and(|d| d > 900_000_000 && d <= HOUR),
                start: false,
                short: false,
            });
        }
    }
    let mut cycles: Vec<Cycle> = vec![];
    let mut partial_k = 0;
    let mut chain_at_start = false;
    let mut prev_closes = false;
    for j in 0..samples.len() {
        if samples[j].cls == 0 {
            continue;
        }
        let run_start = samples[j].brk || j > 0 && samples[j - 1].cls == 0;
        let seen_rise = !samples[j].brk && j > 0 && samples[j - 1].cls == 0;
        let chain_start =
            samples[j].cls == 1 && (samples[j].brk || j == 0 || samples[j - 1].cls != 1);
        if chain_start {
            partial_k = 0;
            chain_at_start = run_start;
        }
        let closes = samples[j].cls == 1
            && if chain_at_start {
                partial_k % 2 == 1
            } else {
                partial_k % 2 == 0
            };
        if samples[j].cls == 1 {
            partial_k += 1;
        }
        let opens = run_start || prev_closes;
        samples[j].start = opens && (!run_start || seen_rise);
        if opens {
            cycles.push(Cycle {
                end: j,
                seen_start: false,
                seen_stop: false,
                on: 0.0,
            });
        }
        let cycle = cycles.last_mut().expect("first positive opens cycle");
        cycle.end = j;
        cycle.seen_start |= samples[j].start;
        cycle.seen_stop |= closes || samples[j].off_next;
        // SQL u float8 * held_s NUMERIC coerces held_s to float8 before multiply.
        let term =
            samples[j].u * crate::schedule_runtime::numeric::seconds(i128::from(samples[j].hold))?;
        let sum = cycle.on + term;
        if sum.is_infinite() && cycle.on.is_finite() && term.is_finite() {
            return Err(crate::schedule_runtime::error::Error::new(
                "source_execution",
                "Floating-point overflow.",
            ));
        }
        cycle.on = sum;
        prev_closes = closes;
    }
    for c in cycles {
        if c.seen_start && c.seen_stop && c.on < r.params["min_on_seconds"] {
            samples[c.end].short = true;
        }
    }
    let mut raw = vec![false; n];
    let mut counted = vec![0; n];
    let mut floor = false;
    let mut left = 0;
    for j in 0..samples.len() {
        while r.times[samples[j].index] - r.times[samples[left].index] > 3_599_999_000 {
            left += 1;
        }
        let window = &samples[left..=j];
        let starts = window.iter().filter(|s| s.start).count();
        let shorts = window.iter().filter(|s| s.short).count();
        let coarse = window.iter().any(|s| s.coarse);
        let fault = starts as f64 > r.params["max_starts_per_hour"]
            || shorts as f64 >= r.params["min_short_cycles"];
        let i = samples[j].index;
        raw[i] = fault;
        if !coarse || fault {
            counted[i] = physical[i];
        }
        floor |= fault && coarse && counted[i] > 0;
    }
    let covered: i64 = counted.iter().sum();
    let fault: i64 = counted
        .iter()
        .zip(&raw)
        .filter(|(_, b)| **b)
        .map(|(t, _)| *t)
        .sum();
    let assessment = if chosen.is_none() {
        "no_run_status"
    } else if covered == 0 {
        "insufficient_trend"
    } else if floor {
        "coarse_floor"
    } else {
        "assessed"
    };
    // Source final division is NUMERIC, followed by explicit float8 casts.
    let cast = |v: Value| v.as_f64().map_or(Value::Null, |f| json!(f));
    let summary = json!({"fault_hours":if covered>0{cast(hours(fault))}else{Value::Null},"covered_hours":if covered>0{cast(hours(covered))}else{json!(0.0)},"fault_pct":if covered>0{cast(pct(fault,covered))}else{Value::Null},"assessment":assessment});
    Ok(response(r, summary, raw.clone(), raw, &physical, &counted))
}
