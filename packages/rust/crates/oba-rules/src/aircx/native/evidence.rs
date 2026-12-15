use crate::aircx::native::{
    boundary::{associated, Run},
    numeric::{self, finite, mean},
};
use serde_json::Value;
use std::collections::BTreeMap;
#[derive(Clone, Default)]
pub struct Sample {
    pub tick: i64,
    pub means: BTreeMap<String, f64>,
    pub members: BTreeMap<String, Vec<f64>>,
    pub target: Option<f64>,
    pub proof: bool,
}
pub struct Current {
    pub sample: Sample,
    pub proof: &'static str,
    pub parent: &'static str,
    pub reason: Option<&'static str>,
    pub unavailable: Vec<String>,
}
fn cohort(
    c: &Value,
    values: &Value,
    group: &str,
) -> std::result::Result<(f64, Vec<f64>), &'static str> {
    let unit = c["unit"].as_str().unwrap();
    let mut raw = vec![];
    let mut missing = false;
    for m in c["members"].as_array().unwrap() {
        let v = values[m["column"].as_str().unwrap()]
            .as_f64()
            .filter(|v| v.is_finite())
            .filter(|v| unit != "%" || (0.0..=100.0).contains(v));
        if let Some(v) = v {
            raw.push(v);
        } else {
            missing = true;
        }
    }
    if missing {
        return Err("missing_evidence");
    }
    let mut converted = vec![];
    for v in raw {
        converted.push(numeric::convert(v, unit, group).ok_or("arithmetic_unavailable")?);
    }
    Ok((mean(&converted).ok_or("arithmetic_unavailable")?, converted))
}
fn proof(run: &Run, values: &Value) -> (&'static str, Option<&'static str>, Vec<String>) {
    let p = &run.binding["proof"];
    let c = &p["cohort"];
    if p["kind"] == "status-any" {
        let vals: Vec<_> = c["members"]
            .as_array()
            .unwrap()
            .iter()
            .map(|m| {
                values[m["column"].as_str().unwrap()]
                    .as_f64()
                    .filter(|v| *v == 0.0 || *v == 1.0)
            })
            .collect();
        if vals.contains(&Some(1.0)) {
            ("on", None, vec![])
        } else if vals.iter().all(Option::is_some) {
            ("off", None, vec![])
        } else {
            (
                "unknown",
                Some("proof_unknown"),
                vec![c["cohortId"].as_str().unwrap().into()],
            )
        }
    } else {
        match cohort(c, values, &run.group) {
            Ok((v, _)) => (
                if v > run.p("operationSpeedThreshold") {
                    "on"
                } else {
                    "off"
                },
                None,
                vec![],
            ),
            Err(r) => (
                "unknown",
                Some(if r == "arithmetic_unavailable" {
                    r
                } else {
                    "proof_unknown"
                }),
                vec![c["cohortId"].as_str().unwrap().into()],
            ),
        }
    }
}
pub fn current(run: &Run, i: usize) -> Current {
    let values = &run.rows[i]["values"];
    let (proof, proof_reason, mut unavailable) = proof(run, values);
    let mut sample = Sample {
        tick: run.clocks[i].tick,
        proof: proof == "on",
        ..Default::default()
    };
    if proof == "unknown" || (run.group != "airside" && proof != "on") {
        return Current {
            sample,
            proof,
            parent: if proof == "off" {
                "excluded"
            } else {
                "unknown"
            },
            reason: Some(proof_reason.unwrap_or("proof_off")),
            unavailable,
        };
    }
    let required: &[&str] = match run.group.as_str() {
        "airside" => &[
            "supplyTemperature",
            "ductPressure",
            "zoneDampers",
            "zoneReheat",
        ],
        "hot-water" => &[
            "loopPressure",
            "supplyWaterTemperature",
            "returnWaterTemperature",
            "pumpCommands",
        ],
        _ => &[
            "outdoorTemperature",
            "returnTemperature",
            "mixedTemperature",
            "coolingCommand",
            "outdoorDamperCommand",
        ],
    };
    let mut missing = false;
    let mut arithmetic = false;
    for k in required {
        let c = &run.binding["cohorts"][k];
        match cohort(c, values, &run.group) {
            Ok((v, m)) => {
                sample.means.insert((*k).into(), v);
                sample.members.insert((*k).into(), m);
            }
            Err(r) => {
                unavailable.push(c["cohortId"].as_str().unwrap().into());
                if r == "arithmetic_unavailable" {
                    arithmetic = true;
                } else {
                    missing = true;
                }
            }
        }
    }
    unavailable.sort();
    unavailable.dedup();
    if proof == "unknown" || missing || arithmetic {
        return Current {
            sample,
            proof,
            parent: "unknown",
            reason: Some(if proof == "unknown" {
                proof_reason.unwrap()
            } else if arithmetic {
                "arithmetic_unavailable"
            } else {
                "missing_evidence"
            }),
            unavailable,
        };
    }
    let mut outside = false;
    if run.group == "hot-water" {
        for (key, lo, hi) in [
            ("loopPressure", "minimumLoopPressure", "maximumLoopPressure"),
            (
                "supplyWaterTemperature",
                "minimumSupplyWaterTemperature",
                "maximumSupplyWaterTemperature",
            ),
            (
                "returnWaterTemperature",
                "minimumReturnWaterTemperature",
                "maximumReturnWaterTemperature",
            ),
        ] {
            let v = sample.means[key];
            outside |= v <= run.p(lo) || v >= run.p(hi);
        }
    } else if run.group == "economizer" {
        for (key, lo, hi) in [
            (
                "outdoorTemperature",
                "minimumOutdoorTemperature",
                "maximumOutdoorTemperature",
            ),
            (
                "returnTemperature",
                "minimumReturnTemperature",
                "maximumReturnTemperature",
            ),
            (
                "mixedTemperature",
                "minimumMixedTemperature",
                "maximumMixedTemperature",
            ),
        ] {
            let v = sample.means[key];
            outside |= v <= run.p(lo) || v >= run.p(hi);
        }
        if !outside {
            match finite(sample.means["outdoorTemperature"] - sample.means["returnTemperature"]) {
                Some(d) => outside = d.abs() < run.p("minimumTemperatureSeparation"),
                None => {
                    return Current {
                        sample,
                        proof,
                        parent: "unknown",
                        reason: Some("arithmetic_unavailable"),
                        unavailable,
                    }
                }
            }
        }
    }
    if outside {
        return Current {
            sample,
            proof,
            parent: "excluded",
            reason: Some("global_outside_envelope"),
            unavailable,
        };
    }
    Current {
        sample,
        proof,
        parent: "eligible",
        reason: None,
        unavailable,
    }
}
pub fn selected_target(run: &Run, s: &mut Sample, i: usize) -> Option<&'static str> {
    let target = associated(&run.id)?;
    let b = &run.binding["optionalTargets"][target];
    if b["kind"] == "absent" {
        return Some("missing_evidence");
    }
    match cohort(b, &run.rows[i]["values"], &run.group) {
        Ok((v, _)) => {
            s.target = Some(v);
            None
        }
        Err(r) => Some(r),
    }
}
pub fn leaf_oat(run: &Run, s: &mut Sample, i: usize) -> Option<&'static str> {
    if run.id != "aircx.hw.high-loop-pressure" {
        return None;
    }
    match cohort(
        &run.binding["cohorts"]["outdoorTemperature"],
        &run.rows[i]["values"],
        &run.group,
    ) {
        Ok((v, m)) => {
            s.means.insert("outdoorTemperature".into(), v);
            s.members.insert("outdoorTemperature".into(), m);
            None
        }
        Err(r) => Some(r),
    }
}
pub fn applicability(run: &Run, s: &Sample) -> std::result::Result<bool, &'static str> {
    if ![
        "aircx.econ.insufficient-economizing",
        "aircx.econ.unnecessary-economizing",
        "aircx.econ.excess-outdoor-intake",
    ]
    .contains(&run.id.as_str())
    {
        return Ok(true);
    }
    let d = if run.binding["economizerMethod"] == "differential-dry-bulb" {
        finite(s.means["returnTemperature"] - s.means["outdoorTemperature"])
    } else {
        finite(run.p("fixedHighLimitTemperature") - s.means["outdoorTemperature"])
    }
    .ok_or("arithmetic_unavailable")?;
    let favorable = d > run.p("economizerTemperatureMargin");
    if run.id == "aircx.econ.insufficient-economizing" {
        Ok(favorable && s.means["coolingCommand"] > run.p("coolingCallThreshold"))
    } else {
        Ok(!favorable)
    }
}
