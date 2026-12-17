use super::{
    clock::HOUR,
    input::History,
    parameters::Parameters,
    predicates::{C, D, H},
};
use std::collections::BTreeMap;
pub(crate) fn evaluate(
    history: &History,
    fans: &[Option<bool>],
    p: &Parameters,
    capture: Option<&mut serde_json::Map<String, serde_json::Value>>,
) -> (Vec<bool>, Vec<bool>, Vec<bool>) {
    let enabled = p.get("require_run_proof") >= 0.5;
    let mode_bound = history
        .rows
        .iter()
        .any(|r| r["operating_mode_status"].is_some());
    let mut known = Vec::new();
    let mut on = Vec::new();
    let mut last: Option<(i128, f64)> = None;
    for (tick, row) in history.ticks.iter().zip(&history.rows) {
        if let Some(value) = row["operating_mode_status"] {
            last = Some((*tick, value));
        }
        known.push(!mode_bound || last.is_some_and(|(t, _)| tick - t <= HOUR));
        on.push(!mode_bound || last.is_some_and(|(_, v)| v > 0.05));
    }
    let mut counts: BTreeMap<i128, [usize; 4]> = BTreeMap::new();
    let mut previous = None;
    let mut states = vec![None; history.rows.len()];
    for (index, ((tick, row), fan)) in history
        .ticks
        .iter()
        .zip(&history.rows)
        .zip(fans)
        .enumerate()
    {
        if enabled && !row["operating_status"].is_some_and(|v| v > 0.05) {
            continue;
        }
        let state = if *fan != Some(true) {
            0
        } else if row[C].is_some_and(|v| v > 0.1) {
            3
        } else if row[D].is_some_and(|v| v > 0.5) {
            2
        } else if row[H].is_some_and(|v| v > 0.0) {
            4
        } else {
            1
        };
        states[index] = Some(state as f64);
        let hour = counts.entry(tick.div_euclid(HOUR) * HOUR).or_insert([0; 4]);
        if state != 0 && previous.is_some_and(|v| v != state) {
            hour[state - 1] += 1;
        }
        previous = Some(state);
    }
    let raw = history
        .ticks
        .iter()
        .zip(&history.rows)
        .enumerate()
        .map(|(i, (tick, row))| {
            let permitted = !enabled || row["operating_status"].is_some_and(|v| v > 0.05);
            let entries = counts
                .get(&(tick.div_euclid(HOUR) * HOUR))
                .copied()
                .unwrap_or([0; 4]);
            permitted
                && known[i]
                && on[i]
                && (*entries.iter().max().unwrap_or(&0) as f64) > p.get("delta_os_max")
        })
        .collect();
    if let Some(c) = capture {
        c.insert("operatingState".into(), serde_json::json!(states));
        c.insert(
            "modeKnown".into(),
            serde_json::json!(known
                .iter()
                .map(|v| if *v { 1.0 } else { 0.0 })
                .collect::<Vec<_>>()),
        );
        c.insert(
            "modeOn".into(),
            serde_json::json!(on
                .iter()
                .map(|v| if *v { 1.0 } else { 0.0 })
                .collect::<Vec<_>>()),
        );
        for (offset, key) in [
            "entriesMinOA",
            "entriesEconomizer",
            "entriesMechanical",
            "entriesHeating",
        ]
        .iter()
        .enumerate()
        {
            let values: Vec<_> = history
                .ticks
                .iter()
                .map(|tick| {
                    counts
                        .get(&(tick.div_euclid(HOUR) * HOUR))
                        .unwrap_or(&[0; 4])[offset] as f64
                })
                .collect();
            c.insert((*key).into(), serde_json::json!(values));
        }
    }
    (raw, known, on)
}
