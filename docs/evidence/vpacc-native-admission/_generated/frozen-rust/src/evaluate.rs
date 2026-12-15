use crate::admission::{Channel, History};
use crate::config::Config;
use crate::{finite, POLICY};
use serde_json::{json, Value};
#[derive(Default)]
struct Report {
    raw: Vec<Option<bool>>,
    error: Vec<Option<f64>>,
    normalized: Vec<Option<f64>>,
    upper: Vec<f64>,
    lower: Vec<f64>,
    reasons: Vec<Option<&'static str>>,
    resets: Vec<Vec<&'static str>>,
    states: Vec<&'static str>,
    elapsed: Vec<Option<String>>,
    upper_crossing: Vec<bool>,
    lower_crossing: Vec<bool>,
    upper_peak: f64,
    lower_peak: f64,
    upper_count: u64,
    lower_count: u64,
    valid_count: u64,
    active: u64,
    covered: u64,
    fault: u64,
    unknown: u64,
    unoccupied: u64,
}
impl Report {
    fn finish(self, status: &str, reason: Option<&str>) -> Value {
        json!({"policyId":POLICY,"raw":self.raw,"confirmed":self.raw,
            "diagnostics": {"diagnosticsVersion":"oba-vpacc-diagnostics-v1",
                "error":self.error,"normalizedScore":self.normalized,
                "upperCusum":self.upper,"lowerCusum":self.lower,"rowReason":self.reasons,
                "resetReasons":self.resets,"occupiedState":self.states,
                "occupiedElapsedMicroseconds":self.elapsed,"upperCrossing":self.upper_crossing,
                "lowerCrossing":self.lower_crossing,"upperPeak":self.upper_peak,
                "lowerPeak":self.lower_peak,"upperCrossingCount":self.upper_count,
                "lowerCrossingCount":self.lower_count,"validSampleCount":self.valid_count,
                "unknownOccupancySeconds":self.unknown as f64 * 60.0},
            "summary":{"status":status,"reason":reason,"activeSeconds":self.active as f64 * 60.0,
                "coveredSeconds":self.covered as f64 * 60.0,"faultSeconds":self.fault as f64 * 60.0}})
    }
}
pub(crate) fn empty(status: &str, reason: &str) -> Value {
    Report::default().finish(status, Some(reason))
}
fn occupancy(v: &Value, numeric: bool) -> Option<bool> {
    if numeric {
        match finite(v) {
            Some(0.0) => Some(false),
            Some(1.0) => Some(true),
            _ => None,
        }
    } else {
        v.as_bool()
    }
}
// Read only the cells the selected current branch requires.
fn current(
    c: Channel,
    h: &History<'_>,
    i: usize,
) -> std::result::Result<Option<f64>, &'static str> {
    let cell = |j: usize| finite(&h.columns[j][i]).ok_or("missing_required_input");
    match c {
        Channel::Flow => Ok(Some(cell(0)? - cell(1)?)),
        Channel::Zone => {
            let zone = cell(0)?;
            let heat = cell(1)?;
            let cool = cell(2)?;
            if heat > cool {
                return Err("input_ineligible");
            }
            Ok(Some(if zone > cool {
                zone - cool
            } else if zone < heat {
                zone - heat
            } else {
                0.0
            }))
        }
        Channel::Reheat => {
            let command = cell(2)?;
            if !(0.0..=100.0).contains(&command) {
                return Err("input_ineligible");
            }
            if command > 0.0 {
                Ok(None)
            } else {
                let up = cell(0)?;
                let down = cell(1)?;
                Ok(Some(down - up))
            }
        }
    }
}
fn normalized(x: f64, c: &Config) -> Option<f64> {
    let centered = x - c.mu;
    if !centered.is_finite() {
        return None;
    }
    let z = centered / c.sigma;
    z.is_finite().then_some(z)
}
fn directional(s: f64, t: f64, z: f64, c: &Config) -> Option<(f64, f64)> {
    let a = s + z;
    if !a.is_finite() {
        return None;
    }
    let b = a - c.kp;
    if !b.is_finite() {
        return None;
    }
    let d = t + z;
    if !d.is_finite() {
        return None;
    }
    let e = d + c.km;
    if !e.is_finite() {
        return None;
    }
    Some((if b > 0.0 { b } else { 0.0 }, if e < 0.0 { e } else { 0.0 }))
}
pub(crate) fn run(c: Channel, h: &History<'_>, cfg: &Config, numeric: bool, floor: f64) -> Value {
    if h.ticks.is_empty() {
        return empty("not_assessed", "no_data");
    }
    let mut report = Report::default();
    let mut onset = None;
    let (mut s, mut t) = (0.0, 0.0);
    let (mut prev_up, mut prev_down) = (false, false);
    let mut held_reasons = std::collections::BTreeSet::new();
    for i in 0..h.ticks.len() {
        let time = h.ticks[i];
        let mut resets = Vec::new();
        if i > 0 && time - h.ticks[i - 1] != 60_000_000 {
            resets.push("clock_gap");
            onset = None;
            s = 0.0;
            t = 0.0;
            prev_up = false;
            prev_down = false;
        }
        let occupied = occupancy(&h.columns.last().unwrap()[i], numeric);
        let (mut reason, state, elapsed) = match occupied {
            None => {
                onset = None;
                (Some("unknown_occupancy"), "unknown", None)
            }
            Some(false) => {
                onset = None;
                (Some("unoccupied"), "unoccupied", None)
            }
            Some(true) => {
                let start = *onset.get_or_insert(time);
                let elapsed = time - start;
                if elapsed < 3_600_000_000 {
                    (Some("occupied_warmup"), "warmup", Some(elapsed.to_string()))
                } else {
                    (None, "ready", Some(elapsed.to_string()))
                }
            }
        };
        let (mut error, mut z, mut raw) = (None, None, None);
        let (mut up_cross, mut down_cross) = (false, false);
        if let Some(r) = reason {
            resets.push(r);
        } else {
            match current(c, h, i) {
                Err(r) => {
                    reason = Some(r);
                    resets.push(r);
                }
                Ok(None) => {
                    error = Some(0.0);
                    raw = Some(false);
                    resets.push("commanded_open_reset");
                }
                Ok(Some(x)) => {
                    if !x.is_finite() {
                        reason = Some("arithmetic_unavailable");
                    } else {
                        error = Some(x);
                        z = normalized(x, cfg);
                        if let Some(score) = z {
                            if let Some((upper, lower)) = directional(s, t, score, cfg) {
                                s = upper;
                                t = lower;
                                let up = s > cfg.hp;
                                let down = t < -cfg.hm;
                                up_cross = up && !prev_up;
                                down_cross = down && !prev_down;
                                prev_up = up;
                                prev_down = down;
                                raw = Some(up || down);
                                report.upper_peak = report.upper_peak.max(s);
                                report.lower_peak = report.lower_peak.min(t);
                                report.upper_count += u64::from(up_cross);
                                report.lower_count += u64::from(down_cross);
                            } else {
                                reason = Some("arithmetic_unavailable");
                            }
                        } else {
                            reason = Some("arithmetic_unavailable");
                        }
                    }
                    if let Some(r) = reason {
                        resets.push(r);
                    }
                }
            }
        }
        if !resets.is_empty() {
            s = 0.0;
            t = 0.0;
            prev_up = false;
            prev_down = false;
        }
        report.valid_count += u64::from(raw.is_some());
        let held = h
            .ticks
            .get(i + 1)
            .is_some_and(|next| *next - time == 60_000_000);
        if held {
            if occupied == Some(true) {
                report.active += 1;
            }
            if occupied == Some(false) {
                report.unoccupied += 1;
            }
            if occupied.is_none() {
                report.unknown += 1;
            }
            if let Some(r) = raw {
                report.covered += 1;
                report.fault += u64::from(r);
            }
            if let Some(r) = reason {
                held_reasons.insert(r);
            }
        }
        report.raw.push(raw);
        report.error.push(error);
        report.normalized.push(z);
        report.upper.push(s);
        report.lower.push(t);
        report.reasons.push(reason);
        report.resets.push(resets);
        report.states.push(state);
        report.elapsed.push(elapsed);
        report.upper_crossing.push(up_cross);
        report.lower_crossing.push(down_cross);
    }
    let (status, reason) = if report.fault > 0 {
        ("fault", None)
    } else if report.covered > 0 {
        if report.covered as f64 / report.active as f64 >= floor {
            ("pass", None)
        } else {
            ("not_assessed", Some("insufficient_coverage"))
        }
    } else if let Some(r) = [
        "unknown_occupancy",
        "arithmetic_unavailable",
        "missing_required_input",
        "input_ineligible",
        "occupied_warmup",
    ]
    .into_iter()
    .find(|r| held_reasons.contains(r))
    {
        ("not_assessed", Some(r))
    } else if report.active > 0 {
        ("not_assessed", Some("no_coverage"))
    } else if report.unoccupied > 0 {
        ("not_applicable", Some("unoccupied"))
    } else {
        ("not_assessed", Some("no_active_time"))
    };
    report.finish(status, reason)
}
