use crate::aircx::native::{
    boundary::Run,
    engine::Sample,
    numeric::{duration, finite, mean},
    output::{self, Leaf},
};
use serde_json::{json, Value};
#[derive(Default)]
pub struct Sensors {
    pub mixing: Vec<Sample>,
    pub open: Vec<Sample>,
    pub timer: Option<i64>,
    pub mix_latch: bool,
    pub open_latch: bool,
    pub mix_pass: Option<i64>,
    pub open_pass: Option<i64>,
    pub mix_expired: bool,
    pub open_expired: bool,
}
impl Sensors {
    pub fn invalidate(&mut self, now: i64, reason: &str, aborts: &mut Vec<Value>) {
        output::abort(aborts, "econ.sensor.mixing", &mut self.mixing, now, reason);
        output::abort(
            aborts,
            "econ.sensor.fully-open",
            &mut self.open,
            now,
            reason,
        );
        self.timer = None;
        self.mix_pass = None;
        self.open_pass = None;
        self.mix_expired = false;
        self.open_expired = false;
    }
    pub fn qualification(&self, open: bool) -> &'static str {
        if self.mix_latch || self.open_latch {
            "blocked_problem"
        } else if self.mix_pass.is_some() && (!open || self.open_pass.is_some()) {
            "qualified"
        } else {
            "unknown"
        }
    }
    pub fn update(
        &mut self,
        run: &Run,
        s: &Sample,
        completed: &mut Vec<Value>,
        aborts: &mut Vec<Value>,
    ) -> (&'static str, bool) {
        let now = s.tick;
        let isopen = s.means["outdoorDamperCommand"] > run.p("fullyOpenDamperThreshold");
        let mix_stale = self.mix_pass.is_some_and(|t| now - t > 3_600_000_000);
        if mix_stale {
            self.mix_pass = None;
            self.mix_expired = true;
        }
        if self.open_pass.is_some_and(|t| now - t > 3_600_000_000) {
            self.open_pass = None;
            self.open_expired = true;
        }
        let emit = run.id == "aircx.econ.temperature-sensor-inconsistency";
        let mut arithmetic = false;
        self.mixing.push(s.clone());
        let span = now - self.mixing[0].tick;
        if !duration(span, run.p("mixingMaximumSpanSeconds")).is_lt() {
            let r = terminal(run, &self.mixing, now, "maximum_span_exceeded", false);
            if emit {
                completed.push(r);
            }
            self.mixing.clear();
        } else if !duration(span, run.p("mixingWindowSeconds")).is_lt()
            && self.mixing.len() as f64 >= run.p("mixingMinimumSamples")
        {
            let (r, a) = mixing(run, &self.mixing, now);
            arithmetic |= a;
            match r["status"].as_str().unwrap() {
                "fault" => {
                    self.mix_latch = true;
                    self.mix_pass = None;
                }
                "pass" => {
                    self.mix_latch = false;
                    self.mix_pass = Some(now);
                    self.mix_expired = false;
                }
                _ => {}
            }
            if emit {
                completed.push(r);
            }
            self.mixing.clear();
        }
        if !isopen {
            output::abort(
                aborts,
                "econ.sensor.fully-open",
                &mut self.open,
                now,
                "leaf_not_applicable",
            );
            self.timer = None;
            self.open_pass = None;
            self.open_expired = false;
        } else {
            let first = self.timer.is_none();
            let start = *self.timer.get_or_insert(now);
            if !first && !duration(now - start, run.p("openStabilizationSeconds")).is_lt() {
                self.open.push(s.clone());
                if self.open.len() as f64 > run.p("openMinimumSamplesExclusive") {
                    let (r, a) = fully_open(run, &self.open, now);
                    arithmetic |= a;
                    match r["status"].as_str().unwrap() {
                        "fault" => {
                            self.open_latch = true;
                            self.open_pass = None;
                        }
                        "pass" => {
                            self.open_latch = false;
                            self.open_pass = Some(now);
                            self.open_expired = false;
                        }
                        _ => {}
                    }
                    if emit {
                        completed.push(r);
                    }
                    self.open.clear();
                    self.timer = None;
                }
            }
        }
        let qualification = self.qualification(isopen);
        let reason = if qualification == "blocked_problem" {
            "sensor_problem"
        } else if qualification == "qualified" {
            ""
        } else if self.mix_expired || (isopen && self.open_expired) {
            "sensor_stale"
        } else {
            "sensor_unknown"
        };
        (reason, arithmetic)
    }
    pub fn pending(&self, run: &Run, now: i64) -> Vec<Value> {
        let mut out = vec![];
        if !self.mixing.is_empty() {
            let span = now - self.mixing[0].tick;
            out.push(output::pending(
                "econ.sensor.mixing",
                &self.mixing,
                if !duration(span, run.p("mixingWindowSeconds")).is_lt()
                    && (self.mixing.len() as f64) < run.p("mixingMinimumSamples")
                {
                    "insufficient_count"
                } else {
                    "window_pending"
                },
            ));
        }
        if !self.open.is_empty() {
            out.push(output::pending(
                "econ.sensor.fully-open",
                &self.open,
                "window_pending",
            ));
        } else if self.timer.is_some() {
            out.push(output::pending("econ.sensor.fully-open", &[], "warmup"));
        }
        out
    }
}
fn terminal(run: &Run, rows: &[Sample], now: i64, reason: &str, open: bool) -> Value {
    let mut r = output::record(
        if open {
            "econ.sensor.fully-open"
        } else {
            "econ.sensor.mixing"
        },
        rows,
        now,
    );
    r["status"] = json!("not_assessed");
    r["reason"] = json!(reason);
    let pairs = if open {
        vec![(
            "meanAbsoluteDifferenceAbove",
            "meanAbsoluteOutdoorMixedDifference",
        )]
    } else {
        vec![
            ("outdoorMinusMixedAbove", "meanOutdoorMinusMixed"),
            ("returnMinusMixedAbove", "meanReturnMinusMixed"),
            ("mixedMinusOutdoorAbove", "meanMixedMinusOutdoor"),
            ("mixedMinusReturnAbove", "meanMixedMinusReturn"),
        ]
    };
    for (c, m) in pairs {
        r["components"]
            .as_array_mut()
            .unwrap()
            .push(output::component(c, None, reason, true));
        r["metrics"][m] = crate::aircx::native::numeric::absent("°F difference", reason, true);
    }
    let _ = run;
    r
}
fn diff(rows: &[Sample], a: &str, b: &str, abs: bool) -> Option<f64> {
    mean(
        &rows
            .iter()
            .map(|r| finite(r.means[a] - r.means[b]).map(|v| if abs { v.abs() } else { v }))
            .collect::<Option<Vec<_>>>()?,
    )
}
fn mixing(run: &Run, rows: &[Sample], now: i64) -> (Value, bool) {
    let mut l = Leaf {
        record: output::record("econ.sensor.mixing", rows, now),
        arithmetic: false,
    };
    let pairs = [
        (
            "outdoorTemperature",
            "mixedTemperature",
            "meanOutdoorMinusMixed",
            "outdoorMinusMixedAbove",
        ),
        (
            "returnTemperature",
            "mixedTemperature",
            "meanReturnMinusMixed",
            "returnMinusMixedAbove",
        ),
        (
            "mixedTemperature",
            "outdoorTemperature",
            "meanMixedMinusOutdoor",
            "mixedMinusOutdoorAbove",
        ),
        (
            "mixedTemperature",
            "returnTemperature",
            "meanMixedMinusReturn",
            "mixedMinusReturnAbove",
        ),
    ];
    let mut vals = [None; 4];
    for (i, (a, b, m, c)) in pairs.iter().enumerate() {
        let skipped = match i {
            0 => false,
            1 => vals[0] == Some(false),
            2 => vals[0] == Some(true) && vals[1] == Some(true),
            3 => vals[2] == Some(false) || (vals[0] == Some(true) && vals[1] == Some(true)),
            _ => false,
        };
        if skipped {
            l.skip(c, m, "°F difference");
        } else {
            let v = l
                .metric(m, "°F difference", diff(rows, a, b, false))
                .map(|v| v > run.p("mixingAllowance"));
            vals[i] = l.test(c, v);
        }
    }
    let conjunction = |a, b| {
        if a == Some(false) || b == Some(false) {
            Some(false)
        } else if a == Some(true) && b == Some(true) {
            Some(true)
        } else {
            None
        }
    };
    let a = conjunction(vals[0], vals[1]);
    let b = conjunction(vals[2], vals[3]);
    let fault = if a == Some(true) || b == Some(true) {
        Some(true)
    } else if a == Some(false) && b == Some(false) {
        Some(false)
    } else {
        None
    };
    l.finish(fault);
    (l.record, l.arithmetic)
}
fn fully_open(run: &Run, rows: &[Sample], now: i64) -> (Value, bool) {
    let mut l = Leaf {
        record: output::record("econ.sensor.fully-open", rows, now),
        arithmetic: false,
    };
    let a = l
        .metric(
            "meanAbsoluteOutdoorMixedDifference",
            "°F difference",
            diff(rows, "outdoorTemperature", "mixedTemperature", true),
        )
        .map(|v| v > run.p("openAllowance"));
    let a = l.test("meanAbsoluteDifferenceAbove", a);
    l.finish(a);
    (l.record, l.arithmetic)
}
