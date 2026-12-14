use super::{
    input::{History, Row},
    parameters::Parameters,
};
pub(crate) fn own_fan(row: &Row) -> Option<bool> {
    row.get("supply_fan_operating_status")
        .copied()
        .flatten()
        .or_else(|| row.get("supply_fan_command").copied().flatten())
        .map(|v| v > 0.05)
}
pub(crate) fn readiness(fans: &[Option<bool>], id: &str, p: &Parameters) -> Vec<bool> {
    let mut consecutive = 0;
    fans.iter()
        .enumerate()
        .map(|(i, fan)| {
            consecutive = if *fan == Some(true) {
                consecutive + 1
            } else {
                0
            };
            match id {
                "FC7" => consecutive >= p.startup_rows,
                "FC6" => consecutive >= p.mode_rows,
                _ => {
                    consecutive >= p.mode_rows.min(i + 1)
                        && (!matches!(id, "FC3" | "FC5" | "FC8" | "FC9")
                            || consecutive >= p.startup_rows)
                }
            }
        })
        .collect()
}
pub(crate) fn confirm(
    raw: &[bool],
    holds: &[i128],
    history: &History,
    p: &Parameters,
) -> Vec<bool> {
    let mut total = 0;
    raw.iter()
        .enumerate()
        .map(|(i, value)| {
            if i == 0 || *value != raw[i - 1] || history.intervals[i - 1].1 {
                total = 0;
            }
            total += holds[i];
            *value && p.confirmation.reached(total)
        })
        .collect()
}
