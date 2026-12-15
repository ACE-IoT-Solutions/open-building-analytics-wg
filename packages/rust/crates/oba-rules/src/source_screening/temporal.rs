use super::{
    config::Config,
    error::Result,
    input::{cell, History},
    predicates,
};
pub(crate) struct Evaluation {
    pub raw: Vec<bool>,
    pub confirmed: Vec<bool>,
    pub active: i128,
    pub covered: i128,
    pub fault: i128,
    pub no_proof: bool,
}
pub(crate) fn evaluate(history: &History, config: &Config) -> Result<Evaluation> {
    let require_proof = config.rule.gated() && config.parameter("requireRunProof") >= 0.5;
    let no_proof = config.rule.gated()
        && ((!history
            .rows
            .iter()
            .any(|r| cell(r, "operating_status").is_some())
            && require_proof)
            || !history.rows.iter().any(|r| predicates::fan(r).is_some()));
    let mut result = Evaluation {
        raw: Vec::new(),
        confirmed: Vec::new(),
        active: 0,
        covered: 0,
        fault: 0,
        no_proof,
    };
    let mut consecutive_on = 0usize;
    let mut streak = 0i128;
    for (i, row) in history.rows.iter().enumerate() {
        let fan = predicates::fan(row);
        consecutive_on = if fan == Some(true) {
            consecutive_on.saturating_add(1)
        } else {
            0
        };
        let raw = predicates::assess(row, config, consecutive_on >= config.startup_rows, i)?;
        if i == 0 || result.raw[i - 1] != raw || history.gap_after[i - 1] {
            streak = 0;
        }
        streak += history.held[i];
        let confirmed = raw && config.confirmation.reached(streak);
        result.raw.push(raw);
        result.confirmed.push(confirmed);
        result.covered += history.held[i];
        if confirmed {
            result.fault += history.held[i];
        }
        let active = !config.rule.gated()
            || fan.is_some()
                && (!require_proof || cell(row, "operating_status").is_some_and(|v| v > 0.05));
        if active {
            result.active += history.held[i];
        }
    }
    Ok(result)
}
