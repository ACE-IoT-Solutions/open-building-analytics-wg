//! PRIVATE typed scientific hydronic gate, no dataframe/object emulation.
//! Numeric source-unit internal stage; prospective SI facade must convert units
//! explicitly (e.g. m3/s to source L/s), not guess them from signal magnitudes.
use super::decimal;

pub(crate) const PROOF: [&str; 13] = [
    "pump_operating_status",
    "chilled_water_pump_operating_status",
    "hw-pump-status",
    "chiller_operating_status",
    "compressor_operating_status",
    "pump-speed-feedback",
    "pump-current",
    "chiller_electric_current",
    "chiller_electric_current",
    "pump-power",
    "chiller_electric_power",
    "chilled_water_volume_flow_rate",
    "water-flow",
];
pub(crate) const COMMAND: [&str; 3] = ["pump-cmd", "chilled_water_pump_command", "hw-pump-cmd"];

/// Values are original numeric observations/missing cells, never supplied proof.
pub(crate) struct Evidence {
    pub rows: usize,
    pub columns: Vec<(String, Vec<Option<f64>>)>,
}

pub(crate) struct Parameters {
    pub require_operational_gate: f64,
    pub startup_delay_min: f64,
    pub minimum_active_coverage_pct: f64,
}

pub(crate) struct Gate {
    pub active: Vec<bool>,
    pub name: Option<String>,
    pub applied: bool,
    pub source: String,
    pub count: usize,
    pub coverage: f64,
    pub missing: bool,
    pub delay: Option<f64>,
}

#[derive(Debug)]
pub(crate) enum Error {
    Shape,
    DuplicateBinding,
    NanInteger,
    InfiniteInteger,
    Numeric(crate::openfdd_profile::error::Error),
}

impl std::fmt::Display for Error {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self {
            Self::Numeric(error) => write!(f, "physical numeric: {error}"),
            other => write!(f, "physical source stage: {other:?}"),
        }
    }
}

fn hydronic(input: &Evidence) -> (Vec<bool>, Option<String>, String) {
    for (roles, suffix) in [
        (PROOF.as_slice(), ""),
        (COMMAND.as_slice(), " (cmd fallback)"),
    ] {
        for role in roles {
            let Some((_, values)) = input.columns.iter().find(|(name, _)| name == role) else {
                continue;
            };
            if !values.iter().any(Option::is_some) {
                continue;
            }
            let active = values
                .iter()
                .map(|value| value.is_some_and(|value| value > 0.05))
                .collect();
            return (active, Some((*role).into()), format!("{role}{suffix}"));
        }
    }
    (vec![false; input.rows], None, "missing_proof_roles".into())
}

pub(crate) fn startup(active: Vec<bool>, poll: f64, delay: f64) -> Result<Vec<bool>, Error> {
    let divisor = if poll.is_nan() || poll > 1.0 {
        poll
    } else {
        1.0
    };
    let threshold = (delay / divisor).ceil();
    if threshold.is_nan() {
        return Err(Error::NanInteger);
    }
    if threshold.is_infinite() {
        return Err(Error::InfiniteInteger);
    }
    // Source int is arbitrary precision. Finite huge thresholds remain valid
    // with no row reaching them, rather than overflowing a usize conversion.
    if threshold > active.len() as f64 {
        return Ok(vec![false; active.len()]);
    }
    let required = if threshold < 1.0 {
        1
    } else {
        threshold as usize
    };
    let mut streak = 0;
    Ok(active
        .into_iter()
        .map(|on| {
            if on {
                streak += 1;
            } else {
                streak = 0;
            }
            on && streak >= required
        })
        .collect())
}

pub(crate) fn gate(input: &Evidence, poll: f64, parameters: &Parameters) -> Result<Gate, Error> {
    // Typed internal shape, not a substitute for future public wire diagnostics.
    for (index, (name, values)) in input.columns.iter().enumerate() {
        if values.len() != input.rows {
            return Err(Error::Shape);
        }
        if input.columns[..index]
            .iter()
            .any(|(other, _)| other == name)
        {
            return Err(Error::DuplicateBinding);
        }
    }
    let mut result = Gate {
        active: vec![true; input.rows],
        name: None,
        applied: false,
        source: "always".into(),
        count: input.rows,
        coverage: 100.0,
        missing: false,
        delay: None,
    };
    let required = parameters.require_operational_gate;
    if required.is_nan() {
        return Err(Error::NanInteger);
    }
    if required.is_infinite() {
        return Err(Error::InfiniteInteger);
    }
    // bool(int(float)) differs from resolved proof's >=0.5; keep old0.9 OFF.
    if required.abs() < 1.0 {
        result.source = "disabled".into();
        return Ok(result);
    }
    let (mut active, mut name, source) = hydronic(input);
    if source.starts_with("missing_proof") {
        result.active = active;
        result.source = source;
        result.missing = true;
        result.count = 0;
        result.coverage = 0.0;
        return Ok(result);
    }
    let delay = parameters.startup_delay_min * 60.0;
    if delay.is_nan() || delay > 0.0 {
        active = startup(active, poll, delay)?;
        name = None;
    }
    let count = active.iter().filter(|on| **on).count();
    let coverage = 100.0 * count as f64 / input.rows.max(1) as f64;
    result.active = active;
    result.name = name;
    result.applied = true;
    result.source = source;
    result.count = count;
    result.coverage = decimal::round(coverage, 1).map_err(Error::Numeric)?;
    result.delay = Some(delay);
    Ok(result)
}

pub(crate) fn equipment_off(gate: &Gate, parameters: &Parameters) -> bool {
    gate.applied && (gate.count == 0 || gate.coverage < parameters.minimum_active_coverage_pct)
}
