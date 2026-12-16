use super::admit::{Request, P, T};
use serde_json::{json, Value};
use std::collections::BTreeMap;
pub fn omitted(id: &str, r: &Request) -> Value {
    let n = r.times.len();
    let nulls = vec![Value::Null; n];
    let sr = vec![json!({"state":null,"reason":"structural_unavailable"}); n];
    let means: BTreeMap<_, _> =
        r.w.keys()
            .map(|s| {
                (
                    s.clone(),
                    vec![json!({"value":null,"ready":false,"reason":"structural_unavailable"}); n],
                )
            })
            .collect();
    let held: Vec<_> = (0..n)
        .map(|i| {
            if i + 1 < n && r.times[i + 1] - r.times[i] == 60_000_000 {
                60.
            } else {
                0.
            }
        })
        .collect();
    json!({"transportId":T,"policyId":P,"ruleId":id,"equipmentId":r.v["equipmentId"],"result":{"policyId":P,"raw":nulls,"unsuppressedConfirmed":nulls,"confirmed":nulls,"summary":{"status":"not_applicable","reason":"structural_unavailable","activeSeconds":0.,"coveredSeconds":0.,"faultSeconds":0.}},"trace":{"timestampUtc":r.v["timestampsUtc"],"state":sr,"processedMeans":means,"transitionCount":nulls,"rawReason":vec!["structural_unavailable";n],"operatorSuppression":nulls,"heldSeconds":held,"segments":[]}})
}
pub fn predicate(
    k: usize,
    p: &BTreeMap<String, f64>,
    mv: &BTreeMap<String, Option<f64>>,
    cs: &[Option<f64>],
    sp: Option<f64>,
    missing: bool,
    count: Option<usize>,
) -> (Option<bool>, Option<&'static str>) {
    if k == 1 {
        return if let Some(c) = count {
            (Some(c as f64 > p["maxTransitions"]), None)
        } else {
            (None, Some("transition_history_warmup"))
        };
    }
    let warm = mv.values().any(Option::is_none);
    if k < 4 {
        let bound = sp.map(|x| if k == 2 { x - p["eS"] } else { x + p["eS"] });
        if bound.is_some_and(|x| !x.is_finite()) {
            return (None, Some("arithmetic_unavailable"));
        }
        if missing || sp.is_none() {
            return (None, Some("missing_required_input"));
        }
        if warm {
            return (None, Some("measurement_warmup"));
        }
        let s = mv["S"].unwrap();
        return (
            Some(
                (if k == 2 {
                    s < bound.unwrap()
                } else {
                    s > bound.unwrap()
                }) && cs[if k == 2 { 0 } else { 1 }].unwrap() >= 99.,
            ),
            None,
        );
    }
    let sq = (p["eR"] * p["eR"] + p["eS"] * p["eS"]).sqrt();
    let bound = if k == 4 {
        sq - p["includedFanRise"]
    } else {
        sq + p["includedFanRise"]
    };
    let delta = match (mv["S"], mv["R"]) {
        (Some(s), Some(r)) => Some(if k == 4 { r - s } else { s - r }),
        _ => None,
    };
    if !bound.is_finite() || delta.is_some_and(|x| !x.is_finite()) {
        return (None, Some("arithmetic_unavailable"));
    }
    if missing {
        return (None, Some("missing_required_input"));
    }
    if warm {
        return (None, Some("measurement_warmup"));
    }
    (Some(delta.unwrap() >= bound), None)
}
