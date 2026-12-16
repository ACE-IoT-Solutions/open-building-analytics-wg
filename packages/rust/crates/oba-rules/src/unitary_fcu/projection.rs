use super::admit::{Request, P};
use std::collections::BTreeMap;
pub fn omitted(id: &str, r: &Request) -> super::output::Output {
    use super::output::{Mean, Output, Result, State, Summary, Trace};
    let n = r.times.len();
    let nulls = vec![None; n];
    let sr = vec![
        State {
            state: None,
            reason: Some("structural_unavailable")
        };
        n
    ];
    let means =
        r.w.keys()
            .map(|s| {
                (
                    s.clone(),
                    vec![
                        Mean {
                            value: None,
                            ready: false,
                            reason: Some("structural_unavailable")
                        };
                        n
                    ],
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
    Output::metadata(
        id,
        &r.v,
        Result {
            policy_id: P,
            raw: nulls.clone(),
            unsuppressed_confirmed: nulls.clone(),
            confirmed: nulls.clone(),
            summary: Summary {
                status: "not_applicable",
                reason: Some("structural_unavailable"),
                active_seconds: 0.,
                covered_seconds: 0.,
                fault_seconds: 0.,
            },
        },
        Trace {
            timestamp_utc: super::output::timestamps(&r.v),
            state: sr,
            processed_means: means,
            transition_count: vec![None; n],
            raw_reason: vec![Some("structural_unavailable"); n],
            operator_suppression: nulls,
            held_seconds: held,
            segments: vec![],
        },
    )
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
