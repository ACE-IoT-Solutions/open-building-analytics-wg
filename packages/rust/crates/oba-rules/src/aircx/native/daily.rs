use crate::aircx::native::{
    boundary::Run,
    clock::Clock,
    engine::{Current, Sample},
    numeric::{self, finite, mean},
    output,
};
use serde_json::{json, Value};
use std::collections::{BTreeMap, BTreeSet};
pub struct Daily {
    pub clock: Clock,
    observed: Vec<Sample>,
    parents: usize,
    targets: Vec<f64>,
    unoccupied: Vec<Sample>,
    hours: BTreeMap<i64, (String, usize, usize)>,
    issues: BTreeSet<String>,
}
const ORDER: [&str; 6] = [
    "data_gap",
    "incomplete_day",
    "missing_evidence",
    "no_eligible_data",
    "insufficient_count",
    "no_unoccupied_data",
];
impl Daily {
    pub fn new(clock: Clock) -> Self {
        let mut d = Self {
            clock,
            observed: vec![],
            parents: 0,
            targets: vec![],
            unoccupied: vec![],
            hours: BTreeMap::new(),
            issues: BTreeSet::new(),
        };
        if d.clock.tick != d.clock.midnight {
            d.issue("incomplete_day");
        }
        d
    }
    pub fn issue(&mut self, s: &str) {
        self.issues.insert(s.into());
    }
    pub fn observe(
        &mut self,
        run: &Run,
        clock: &Clock,
        c: &Current,
        target_reason: Option<&str>,
        gap: bool,
    ) -> &'static str {
        self.observed.push(c.sample.clone());
        if gap {
            self.issue("data_gap");
        }
        let unoccupied = run.id == "aircx.air.unoccupied-fan-operation";
        if unoccupied {
            self.hours
                .entry(clock.hour)
                .or_insert((clock.hour_label.clone(), 0, 0));
        }
        if c.parent == "unknown" {
            self.issue("missing_evidence");
            return "unknown";
        }
        if c.parent == "excluded" {
            return "excluded";
        }
        self.parents += 1;
        if unoccupied {
            let schedule = &run.binding["schedule"];
            let intervals = schedule["dateExceptions"]
                .get(&clock.date)
                .unwrap_or(&schedule["weekly"][clock.weekday.to_string()]);
            let occupied = intervals.as_array().unwrap().iter().any(|x| {
                clock.minute >= x["startMinute"].as_f64().unwrap() as u32
                    && clock.minute < x["endMinute"].as_f64().unwrap() as u32
            });
            if occupied {
                return "excluded";
            }
            self.unoccupied.push(c.sample.clone());
            let h = self.hours.get_mut(&clock.hour).unwrap();
            h.1 += 1;
            if c.sample.proof {
                h.2 += 1;
            }
            "eligible"
        } else if target_reason.is_some() {
            self.issue("missing_evidence");
            "unknown"
        } else {
            self.targets.push(c.sample.target.unwrap());
            "eligible"
        }
    }
    fn flags(&self) -> Vec<String> {
        ORDER
            .iter()
            .filter(|s| self.issues.contains(**s))
            .map(|s| (*s).into())
            .collect()
    }
    fn calendar(&self, run: &Run, flags: &[String]) -> Value {
        json!({"localDate":self.clock.date,"timezone":run.binding["reportingTimezone"],"startMidnightMicros":self.clock.midnight.to_string(),"endMidnightMicros":self.clock.end.to_string(),"qualityIssues":flags})
    }
    pub fn pending(mut self, run: &Run) -> Value {
        self.issue("incomplete_day");
        let flags = self.flags();
        json!({"collectorId":run.collector(),"kind":"local-date","bounds":output::bounds(&self.observed),"reason":"incomplete_day","calendar":self.calendar(run,&flags),"qualityIssues":flags})
    }
    pub fn close(mut self, run: &Run, now: i64) -> Value {
        let unoccupied = run.id == "aircx.air.unoccupied-fan-operation";
        if self.issues.is_empty() {
            if self.parents == 0 {
                self.issue("no_eligible_data");
            } else if (self.parents as f64) < run.p("minimumSamples")
                || (!unoccupied && (self.targets.len() as f64) < run.p("minimumSamples"))
            {
                self.issue("insufficient_count");
            } else if unoccupied && self.unoccupied.is_empty() {
                self.issue("no_unoccupied_data");
            }
        }
        let flags = self.flags();
        let quality = flags.first().map(String::as_str);
        let mut r = output::record(run.collector(), &self.observed, now);
        r["kind"] = json!("local-date");
        r["calendar"] = self.calendar(run, &flags);
        r["metrics"]["parentEligibleCount"] = numeric::available(self.parents as f64, "count");
        if !unoccupied {
            r["metrics"]["targetEligibleCount"] =
                numeric::available(self.targets.len() as f64, "count");
            let unit = run.spec["sourceUnitMetrics"]["targetRange"]
                .as_str()
                .unwrap();
            let range = if self.targets.is_empty() {
                None
            } else {
                let mut lo = self.targets[0];
                let mut hi = lo;
                for v in &self.targets[1..] {
                    if *v < lo {
                        lo = *v;
                    }
                    if *v > hi {
                        hi = *v;
                    }
                }
                finite(hi - lo)
            };
            r["metrics"]["targetRange"] = range
                .map(|v| numeric::available(v, unit))
                .unwrap_or_else(|| {
                    numeric::absent(
                        unit,
                        if self.targets.is_empty() {
                            // The no-data gate skipped target availability entirely.
                            if quality == Some("no_eligible_data") {
                                "no_eligible_data"
                            } else {
                                "target_unavailable"
                            }
                        } else {
                            "arithmetic_unavailable"
                        },
                        false,
                    )
                });
            let component = run.spec["namedComponentOrder"][0].as_str().unwrap();
            if let Some(q) = quality {
                r["status"] = json!("not_assessed");
                r["reason"] = json!(q);
                r["components"] = json!([output::component(component, None, q, true)]);
            } else if let Some(v) = range {
                let fault = if run.id == "aircx.air.no-sat-target-reset" {
                    v <= run.p("satResetAllowance")
                } else if run.id == "aircx.air.no-pressure-target-reset" {
                    v < run.p("ductPressureResetAllowance")
                } else if run.id == "aircx.hw.no-loop-pressure-target-reset" {
                    v < run.p("loopPressureResetAllowance")
                } else {
                    v < run.p("supplyWaterResetAllowance")
                };
                r["status"] = json!(if fault { "fault" } else { "pass" });
                r["components"] = json!([output::component(component, Some(fault), "", false)]);
            } else {
                r["status"] = json!("not_assessed");
                r["reason"] = json!("arithmetic_unavailable");
                r["components"] = json!([output::component(
                    component,
                    None,
                    "arithmetic_unavailable",
                    false
                )]);
            }
        } else {
            let count = self.unoccupied.len();
            let on = self.unoccupied.iter().filter(|s| s.proof).count();
            r["metrics"]["unoccupiedSampleCount"] = numeric::available(count as f64, "count");
            r["metrics"]["unoccupiedOnCount"] = numeric::available(on as f64, "count");
            let mut companion = json!({"id":"unoccupiedPressureInconsistency","state":"not_assessed","reason":"no_unoccupied_data","metrics":{}});
            if let Some(q) = quality {
                r["status"] = json!("not_assessed");
                r["reason"] = json!(q);
                r["components"] = json!([output::component("runFractionAbove", None, q, true)]);
                r["metrics"]["unoccupiedRunPercent"] =
                    numeric::absent("%", if count == 0 { "unobserved" } else { q }, count != 0);
                if count == 0 && q == "no_unoccupied_data" {
                    companion["metrics"]["meanUnoccupiedPressure"] =
                        numeric::absent("inH2O", "unobserved", false);
                } else {
                    companion["state"] = json!("not_evaluated");
                    companion["reason"] = json!(q);
                    companion["metrics"]["meanUnoccupiedPressure"] =
                        numeric::absent("inH2O", q, true);
                }
            } else {
                let percent = (100.0 * on as f64) / count as f64;
                let fault = percent > run.p("unoccupiedRunThreshold");
                r["metrics"]["unoccupiedRunPercent"] = numeric::available(percent, "%");
                r["components"] = json!([output::component(
                    "runFractionAbove",
                    Some(fault),
                    "",
                    false
                )]);
                r["status"] = json!(if fault { "fault" } else { "pass" });
                if fault {
                    companion["state"] = json!("not_evaluated");
                    companion["reason"] = json!("short_circuit");
                    companion["metrics"]["meanUnoccupiedPressure"] =
                        numeric::absent("inH2O", "short_circuit", true);
                } else {
                    let pressure = mean(
                        &self
                            .unoccupied
                            .iter()
                            .map(|s| s.means["ductPressure"])
                            .collect::<Vec<_>>(),
                    );
                    companion["metrics"]["meanUnoccupiedPressure"] = pressure
                        .map(|v| numeric::available(v, "inH2O"))
                        .unwrap_or_else(|| {
                            numeric::absent("inH2O", "arithmetic_unavailable", false)
                        });
                    if let Some(p) = pressure {
                        companion["state"] = json!(if p >= run.p("unoccupiedPressureThreshold") {
                            "fault"
                        } else {
                            "pass"
                        });
                        companion["reason"] = Value::Null;
                    } else {
                        companion["reason"] = json!("arithmetic_unavailable");
                    }
                }
            }
            r["companions"] = json!([companion]);
            let mut hours = vec![];
            for (start, (label, n, on)) in self.hours {
                let percent = if n == 0 {
                    numeric::absent("%", "unobserved", false)
                } else {
                    numeric::available((100.0 * on as f64) / n as f64, "%")
                };
                hours.push(json!({"hourStartMicros":start.to_string(),"localHourWithOffset":label,"unoccupiedSampleCount":n,"onCount":on,"runPercent":percent}));
            }
            r["hourlyObservations"] = json!(hours);
        }
        r
    }
}
