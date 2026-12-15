use crate::aircx::native::evidence::{applicability, current, leaf_oat, selected_target};
pub use crate::aircx::native::evidence::{Current, Sample};
use crate::aircx::native::{
    boundary::{associated, Run, PROFILE},
    daily::Daily,
    numeric::duration,
    output,
    sensor::Sensors,
};
use serde_json::{json, Value};
pub fn evaluate(run: Run) -> Value {
    let mut completed = vec![];
    let mut observations = vec![];
    let mut aborted = vec![];
    let mut bank = vec![];
    let mut startup = None;
    let mut sensors = Sensors::default();
    let mut daily: Option<Daily> = None;
    for i in 0..run.rows.len() {
        let now = run.clocks[i].tick;
        let gap = i > 0 && now - run.clocks[i - 1].tick > 300_000_000;
        if run.daily()
            && daily
                .as_ref()
                .is_some_and(|d| d.clock.date != run.clocks[i].date)
        {
            let mut d = daily.take().unwrap();
            if gap {
                d.issue("data_gap");
            }
            completed.push(d.close(&run, now));
        }
        if gap {
            output::abort(&mut aborted, run.collector(), &mut bank, now, "data_gap");
            startup = None;
            if run.group == "economizer" {
                sensors.invalidate(now, "data_gap", &mut aborted);
            }
        }
        let mut c = current(&run, i);
        let mut reason = c.reason;
        let mut collection = if c.parent == "unknown" {
            "unknown"
        } else if c.parent == "excluded" {
            "excluded"
        } else {
            "collecting"
        };
        let mut daily_eligibility = Value::Null;
        if run.daily() {
            let d = daily.get_or_insert_with(|| Daily::new(run.clocks[i].clone()));
            let target_reason =
                if c.parent == "eligible" && run.id != "aircx.air.unoccupied-fan-operation" {
                    selected_target(&run, &mut c.sample, i)
                } else {
                    None
                };
            if c.parent == "eligible" && target_reason.is_some() {
                let t = associated(&run.id).unwrap();
                if let Some(id) = run.binding["optionalTargets"][t]["cohortId"].as_str() {
                    c.unavailable.push(id.into());
                }
                reason = target_reason;
                collection = "unknown";
            }
            let eligible = d.observe(
                &run,
                &run.clocks[i],
                &c,
                target_reason,
                gap && i > 0 && run.clocks[i - 1].date == run.clocks[i].date,
            );
            daily_eligibility = json!(eligible);
            if eligible == "excluded"
                && run.id == "aircx.air.unoccupied-fan-operation"
                && c.parent == "eligible"
            {
                collection = "leaf_not_applicable";
                reason = Some("leaf_not_applicable");
            }
            if gap && c.parent == "eligible" {
                reason = Some("data_gap");
            }
        } else if c.parent != "eligible" || c.proof == "off" {
            let r = reason.unwrap_or("proof_off");
            output::abort(&mut aborted, run.collector(), &mut bank, now, r);
            startup = None;
            if c.parent == "eligible" {
                collection = "excluded";
                reason = Some("proof_off");
            }
            if run.group == "economizer" {
                sensors.invalidate(now, r, &mut aborted);
            }
        } else {
            let mut can_collect = true;
            let mut attempted_arithmetic = false;
            if run.group == "airside" {
                let start = *startup.get_or_insert(now);
                if now - start < 900_000_000 {
                    can_collect = false;
                    collection = "warmup";
                    reason = Some("warmup");
                }
            } else if run.group == "economizer" {
                let (r, a) = sensors.update(&run, &c.sample, &mut completed, &mut aborted);
                attempted_arithmetic |= a;
                if run.id != "aircx.econ.temperature-sensor-inconsistency" && !r.is_empty() {
                    can_collect = false;
                    collection = "sensor_blocked";
                    reason = Some(r);
                    output::abort(&mut aborted, run.collector(), &mut bank, now, r);
                }
            }
            if run.id == "aircx.econ.temperature-sensor-inconsistency" {
                can_collect = false;
                collection = "collecting";
            }
            if can_collect {
                if let Some(r) = leaf_oat(&run, &mut c.sample, i) {
                    can_collect = false;
                    collection = "unknown";
                    reason = Some(r);
                    c.unavailable.push(
                        run.binding["cohorts"]["outdoorTemperature"]["cohortId"]
                            .as_str()
                            .unwrap()
                            .into(),
                    );
                    output::abort(&mut aborted, run.collector(), &mut bank, now, r);
                }
            }
            if can_collect {
                match applicability(&run, &c.sample) {
                    Ok(true) => {}
                    Ok(false) => {
                        can_collect = false;
                        collection = "leaf_not_applicable";
                        reason = Some("leaf_not_applicable");
                        output::abort(
                            &mut aborted,
                            run.collector(),
                            &mut bank,
                            now,
                            "leaf_not_applicable",
                        );
                    }
                    Err(r) => {
                        can_collect = false;
                        collection = "unknown";
                        reason = Some(r);
                        output::abort(&mut aborted, run.collector(), &mut bank, now, r);
                    }
                }
            }
            if can_collect {
                if run.group == "airside"
                    && !bank.is_empty()
                    && !duration(
                        bank.last().unwrap().tick - bank[0].tick,
                        run.p("analysisWindowSeconds"),
                    )
                    .is_lt()
                {
                    if (bank.len() as f64) < run.p("minimumSamples") {
                        completed.push(output::terminal(&run, &bank, now, "insufficient_count"));
                    } else {
                        let (r, a) = crate::aircx::native::leaves::evaluate(&run, &bank, now);
                        completed.push(r);
                        attempted_arithmetic |= a;
                    }
                    bank.clear();
                }
                if associated(&run.id).is_some() {
                    selected_target(&run, &mut c.sample, i);
                }
                bank.push(c.sample.clone());
                if run.group != "airside" {
                    let span = now - bank[0].tick;
                    if run.group == "economizer"
                        && !duration(span, run.p("maximumSpanSeconds")).is_lt()
                    {
                        completed.push(output::terminal(&run, &bank, now, "maximum_span_exceeded"));
                        bank.clear();
                    } else if !duration(span, run.p("analysisWindowSeconds")).is_lt()
                        && (run.group == "hot-water"
                            || bank.len() as f64 >= run.p("minimumSamples"))
                    {
                        if (bank.len() as f64) < run.p("minimumSamples") {
                            completed.push(output::terminal(
                                &run,
                                &bank,
                                now,
                                "insufficient_count",
                            ));
                        } else {
                            let (r, a) = crate::aircx::native::leaves::evaluate(&run, &bank, now);
                            completed.push(r);
                            attempted_arithmetic |= a;
                        }
                        bank.clear();
                    }
                }
            }
            if attempted_arithmetic {
                reason = Some("arithmetic_unavailable");
            }
            if gap {
                reason = Some("data_gap");
            }
        }
        c.unavailable.sort();
        c.unavailable.dedup();
        let econ = run.group == "economizer";
        let open = c
            .sample
            .means
            .get("outdoorDamperCommand")
            .is_some_and(|d| *d > run.p("fullyOpenDamperThreshold"));
        observations.push(json!({"timestampMicros":now.to_string(),"localDate":run.clocks[i].date,"proof":c.proof,"parentEligibility":c.parent,"collectionEligibility":collection,"dailyEligibility":daily_eligibility,"reason":reason,"unavailableCohortIds":c.unavailable,"sensorQualification":if econ{json!(sensors.qualification(open))}else{Value::Null},"sensorLatches":if econ{json!({"mixing":sensors.mix_latch,"fullyOpen":sensors.open_latch})}else{Value::Null},"sensorPassAtMicros":if econ{json!({"mixing":sensors.mix_pass.map(|v|v.to_string()),"fullyOpen":sensors.open_pass.map(|v|v.to_string())})}else{Value::Null}}));
    }
    let mut pending = vec![];
    if let Some(d) = daily {
        pending.push(d.pending(&run));
    }
    if run.group == "economizer" && !run.clocks.is_empty() {
        pending.extend(sensors.pending(&run, run.clocks.last().unwrap().tick));
    }
    if !bank.is_empty() {
        let span = bank.last().unwrap().tick - bank[0].tick;
        let reason = if run.group == "economizer"
            && !duration(span, run.p("analysisWindowSeconds")).is_lt()
            && (bank.len() as f64) < run.p("minimumSamples")
        {
            "insufficient_count"
        } else {
            "window_pending"
        };
        pending.push(output::pending(run.collector(), &bank, reason));
    } else if run.group == "airside" && !run.daily() && startup.is_some() {
        pending.push(output::pending(run.collector(), &[], "warmup"));
    }
    let rank = |id: &str| match id {
        "econ.sensor.mixing" => 0,
        "econ.sensor.fully-open" => 1,
        _ => 2,
    };
    aborted.sort_by_key(|r| {
        (
            r["interruptedAtMicros"]
                .as_str()
                .unwrap()
                .parse::<i64>()
                .unwrap(),
            rank(r["collectorId"].as_str().unwrap()),
        )
    });
    completed.sort_by_key(|r| {
        (
            r["emittedAtMicros"]
                .as_str()
                .unwrap()
                .parse::<i64>()
                .unwrap(),
            rank(r["collectorId"].as_str().unwrap()),
        )
    });
    json!({"profileId":PROFILE,"conditionId":run.id,"groupId":run.group,"equipmentId":run.binding["equipmentId"],"inputCount":run.rows.len(),"completedRecords":completed,"observationEligibility":observations,"pendingState":pending,"abortedBanks":aborted,"parameterEvidence":run.evidence})
}
