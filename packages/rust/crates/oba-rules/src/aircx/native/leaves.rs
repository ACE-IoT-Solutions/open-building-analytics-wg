use crate::aircx::native::{
    boundary::{associated, Run},
    engine::Sample,
    numeric::{self, finite, mean},
    output::{self, Leaf},
};
use serde_json::{json, Value};
fn avg(rows: &[Sample], key: &str) -> Option<f64> {
    mean(
        &rows
            .iter()
            .map(|r| r.means.get(key).copied())
            .collect::<Option<Vec<_>>>()?,
    )
}
fn paired(rows: &[Sample], a: &str, b: &str, abs: bool) -> Option<f64> {
    mean(
        &rows
            .iter()
            .map(|r| {
                let d = finite(r.means[a] - r.means[b])?;
                Some(if abs { d.abs() } else { d })
            })
            .collect::<Option<Vec<_>>>()?,
    )
}
fn fraction(rows: &[Sample], key: &str, threshold: f64) -> Option<f64> {
    let values: Vec<_> = rows
        .iter()
        .map(|r| {
            r.members[key].iter().filter(|v| **v > threshold).count() as f64
                / r.members[key].len() as f64
        })
        .collect();
    finite(mean(&values)? * 100.0)
}
fn q(rows: &[Sample]) -> Option<f64> {
    let ratios = rows
        .iter()
        .map(|r| {
            finite(
                finite(r.means["mixedTemperature"] - r.means["returnTemperature"])?
                    / finite(r.means["outdoorTemperature"] - r.means["returnTemperature"])?,
            )
        })
        .collect::<Option<Vec<_>>>()?;
    finite(mean(&ratios)? * 100.0)
}
fn halves(rows: &[Sample], upper: bool) -> Option<f64> {
    let mut values: Vec<_> = rows.iter().map(|r| r.means["zoneDampers"]).collect();
    values.sort_by(|a, b| b.partial_cmp(a).unwrap());
    let split = values.len().div_ceil(2);
    mean(if upper {
        &values[..split]
    } else {
        &values[split..]
    })
}
fn and(a: Option<bool>, b: Option<bool>) -> Option<bool> {
    if a == Some(false) || b == Some(false) {
        Some(false)
    } else if a == Some(true) && b == Some(true) {
        Some(true)
    } else {
        None
    }
}
fn tracking(run: &Run, rows: &[Sample]) -> Value {
    let id = run.spec["companionOrder"][0].as_str().unwrap();
    let target = associated(&run.id).unwrap();
    let bound = &run.binding["optionalTargets"][target];
    let mut c = json!({"id":id,"state":"not_assessed","reason":"target_unavailable","metrics":{}});
    if bound["kind"] == "absent" {
        return c;
    }
    if rows.iter().any(|r| r.target.is_none()) {
        c["reason"] = json!("missing_evidence");
        return c;
    }
    let source = match target {
        "supplyTemperatureTarget" => "supplyTemperature",
        "ductPressureTarget" => "ductPressure",
        "loopPressureTarget" => "loopPressure",
        _ => "supplyWaterTemperature",
    };
    let unit = if target.contains("Temperature") {
        "°F"
    } else if run.group == "airside" {
        "inH2O"
    } else {
        "psi"
    };
    let diffunit = if unit == "°F" {
        "°F difference"
    } else {
        unit
    };
    let differences = rows
        .iter()
        .map(|r| finite(r.target.unwrap() - r.means[source]).map(f64::abs))
        .collect::<Option<Vec<_>>>();
    let difference = differences.as_deref().and_then(mean);
    let targetmean = mean(&rows.iter().map(|r| r.target.unwrap()).collect::<Vec<_>>());
    for (k, u, v) in [
        ("meanAbsoluteTargetDifference", diffunit, difference),
        ("meanTarget", unit, targetmean),
    ] {
        c["metrics"][k] = v
            .map(|v| numeric::available(v, u))
            .unwrap_or_else(|| numeric::absent(u, "arithmetic_unavailable", false));
    }
    let percent = difference.zip(targetmean).and_then(|(d, t)| {
        if t == 0.0 {
            None
        } else {
            finite(finite(d / t)? * 100.0)
        }
    });
    c["metrics"]["trackingPercent"] = percent
        .map(|v| numeric::available(v, "%"))
        .unwrap_or_else(|| numeric::absent("%", "arithmetic_unavailable", false));
    if let Some(v) = percent {
        c["state"] = json!(if v > run.p("trackingAllowance") {
            "fault"
        } else {
            "pass"
        });
        c["reason"] = Value::Null;
    } else {
        c["reason"] = json!("arithmetic_unavailable");
    }
    c
}
pub fn evaluate(run: &Run, rows: &[Sample], now: i64) -> (Value, bool) {
    let mut l = Leaf::new(run, rows, now);
    let fault = match run.id.as_str() {
        "aircx.air.low-sat" => {
            let a = l
                .metric(
                    "reheatFractionPercent",
                    "%",
                    fraction(rows, "zoneReheat", run.p("reheatOnThreshold")),
                )
                .map(|v| v > run.p("reheatFractionThreshold"));
            let a = l.test("reheatFractionAbove", a);
            let b = if a == Some(false) {
                l.skip("meanReheatAbove", "meanReheatCommand", "%");
                None
            } else {
                let b = l
                    .metric("meanReheatCommand", "%", avg(rows, "zoneReheat"))
                    .map(|v| v > run.p("meanReheatThreshold"));
                l.test("meanReheatAbove", b)
            };
            and(a, b)
        }
        "aircx.air.high-sat" => {
            let a = l
                .metric(
                    "highDamperFractionPercent",
                    "%",
                    fraction(rows, "zoneDampers", run.p("highDamperThreshold")),
                )
                .map(|v| v > run.p("highDamperFractionThreshold"));
            let a = l.test("highDamperFractionAbove", a);
            let b = if a == Some(false) {
                l.skip("reheatFractionBelow", "reheatFractionPercent", "%");
                None
            } else {
                let b = l
                    .metric(
                        "reheatFractionPercent",
                        "%",
                        fraction(rows, "zoneReheat", run.p("reheatOnThreshold")),
                    )
                    .map(|v| v < run.p("reheatFractionThreshold"));
                l.test("reheatFractionBelow", b)
            };
            and(a, b)
        }
        "aircx.air.low-duct-pressure" => {
            let a = l
                .metric("upperHalfMeanDamper", "%", halves(rows, true))
                .map(|v| v > run.p("pressureUpperDamperThreshold"));
            let a = l.test("upperHalfAbove", a);
            let b = if a == Some(false) {
                l.skip("lowerHalfAbove", "lowerHalfMeanDamper", "%");
                None
            } else {
                let b = l
                    .metric("lowerHalfMeanDamper", "%", halves(rows, false))
                    .map(|v| v > run.p("pressureLowerDamperThreshold"));
                l.test("lowerHalfAbove", b)
            };
            and(a, b)
        }
        "aircx.air.high-duct-pressure" => {
            let a = l
                .metric("upperHalfMeanDamper", "%", halves(rows, true))
                .map(|v| v <= run.p("highPressureDamperThreshold"));
            l.test("upperHalfAtMost", a)
        }
        "aircx.hw.high-loop-pressure" => {
            let a = l
                .metric("meanPumpCommand", "%", avg(rows, "pumpCommands"))
                .map(|v| v > run.p("highPressurePumpThreshold"));
            let a = l.test("pumpAbove", a);
            let b = if a == Some(false) {
                l.skip("outdoorAbove", "meanOutdoorTemperature", "°F");
                None
            } else {
                let b = l
                    .metric(
                        "meanOutdoorTemperature",
                        "°F",
                        avg(rows, "outdoorTemperature"),
                    )
                    .map(|v| v > run.p("highPressureOutdoorThreshold"));
                l.test("outdoorAbove", b)
            };
            and(a, b)
        }
        "aircx.hw.high-supply-water-temperature" => {
            let a = l
                .metric("meanPumpCommand", "%", avg(rows, "pumpCommands"))
                .map(|v| v < run.p("highSupplyPumpThreshold"));
            let a = l.test("pumpBelow", a);
            let b = if a == Some(false) {
                l.skip("supplyAbove", "meanSupplyWaterTemperature", "°F");
                None
            } else {
                let b = l
                    .metric(
                        "meanSupplyWaterTemperature",
                        "°F",
                        avg(rows, "supplyWaterTemperature"),
                    )
                    .map(|v| v > run.p("highSupplyWaterThreshold"));
                l.test("supplyAbove", b)
            };
            and(a, b)
        }
        "aircx.hw.low-water-delta-t" => {
            let d = l.metric(
                "meanPairedWaterDelta",
                "°F difference",
                paired(
                    rows,
                    "supplyWaterTemperature",
                    "returnWaterTemperature",
                    false,
                ),
            );
            let d = l
                .metric(
                    "deltaDeficit",
                    "°F difference",
                    d.and_then(|d| finite(run.p("desiredWaterDifference") - d)),
                )
                .map(|d| d > run.p("waterDifferenceDeficitAllowance"));
            l.test("deltaDeficitAbove", d)
        }
        "aircx.econ.unnecessary-economizing" => {
            let a = l
                .metric("meanDamper", "%", avg(rows, "outdoorDamperCommand"))
                .map(|v| v > run.p("excessDamperThreshold"));
            l.test("damperAbove", a)
        }
        "aircx.econ.insufficient-economizing" => {
            let d = l.metric("meanDamper", "%", avg(rows, "outdoorDamperCommand"));
            let a = l.test(
                "damperBelow",
                d.map(|v| v < run.p("economizingDamperThreshold")),
            );
            if a == Some(true) {
                l.record["components"]
                    .as_array_mut()
                    .unwrap()
                    .push(output::component(
                        "damperAtLeast",
                        None,
                        "short_circuit",
                        true,
                    ));
                l.skip("fractionBelow", "meanThermalOutdoorFraction", "%");
                Some(true)
            } else {
                let b = l.test(
                    "damperAtLeast",
                    d.map(|v| v >= run.p("economizingDamperThreshold")),
                );
                let c = if b == Some(false) {
                    l.skip("fractionBelow", "meanThermalOutdoorFraction", "%");
                    None
                } else {
                    let q = l
                        .metric("meanThermalOutdoorFraction", "%", q(rows))
                        .map(|v| v < run.p("economizingFractionThreshold"));
                    l.test("fractionBelow", q)
                };
                match (a, and(b, c)) {
                    (Some(true), _) | (_, Some(true)) => Some(true),
                    (Some(false), Some(false)) => Some(false),
                    _ => None,
                }
            }
        }
        "aircx.econ.excess-outdoor-intake" | "aircx.econ.insufficient-outdoor-intake" => {
            let q = l.metric("meanThermalOutdoorFraction", "%", q(rows));
            let reliable = l.test("reliableFraction", q.map(|q| q > 0.0 && q < 125.0));
            if reliable != Some(true) {
                if run.id.contains("excess") {
                    l.skip("damperExcess", "meanDamper", "%");
                    l.skip("fractionExcess", "fractionExcess", "percentage-points");
                } else {
                    l.skip(
                        "fractionShortfall",
                        "fractionShortfall",
                        "percentage-points",
                    );
                }
                l.finish(None);
                if reliable == Some(false) {
                    l.record["reason"] = json!("unreliable_fraction");
                }
                return (l.record, l.arithmetic);
            }
            if run.id.contains("excess") {
                let a = l
                    .metric("meanDamper", "%", avg(rows, "outdoorDamperCommand"))
                    .map(|v| v > run.p("excessDamperThreshold"));
                let a = l.test("damperExcess", a);
                let b = l
                    .metric(
                        "fractionExcess",
                        "percentage-points",
                        q.and_then(|q| finite(q - run.p("desiredOutdoorFraction"))),
                    )
                    .map(|v| v > run.p("excessOutdoorFractionAllowance"));
                let b = l.test("fractionExcess", b);
                if a == Some(true) || b == Some(true) {
                    Some(true)
                } else if a == Some(false) && b == Some(false) {
                    Some(false)
                } else {
                    None
                }
            } else {
                let d = l
                    .metric(
                        "fractionShortfall",
                        "percentage-points",
                        q.and_then(|q| finite(run.p("desiredOutdoorFraction") - q)),
                    )
                    .map(|v| v > run.p("insufficientOutdoorFractionAllowance"));
                l.test("fractionShortfall", d)
            }
        }
        _ => unreachable!(),
    };
    l.finish(fault);
    if !run.spec["companionOrder"].as_array().unwrap().is_empty() {
        l.record["companions"]
            .as_array_mut()
            .unwrap()
            .push(tracking(run, rows));
    }
    (l.record, l.arithmetic)
}
