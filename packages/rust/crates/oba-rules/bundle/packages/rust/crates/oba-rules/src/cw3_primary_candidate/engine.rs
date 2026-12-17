//! PRIVATE complete numeric scientific composition, not public ingestion/gates.
//! Inputs are qualified source-valued numbers after explicit SI unit conversion.
//! No dataframe/object runtime or caller-provided assessment/state is accepted.
use super::{
    decimal,
    physical::{self, Evidence, Gate},
    quality::{self, FrameQuality},
    raw::{self, Rule},
    resolved,
    summary::{self, Summary},
    time::Index,
    weather, weather_math,
};
const WATER: &str = "supply_condenser_water_temperature";
const WET: &str = "weather_service_air_wet_bulb_temperature";
const DRY: &str = "weather_service_air_temperature";
const RH: &str = "weather_service_air_relative_humidity";
const DEW: &str = "weather_service_air_dew_point_temperature";

pub(crate) struct Configuration {
    pub raw: raw::Parameters,
    pub physical: physical::Parameters,
    pub require_run_proof: Option<f64>,
    pub binding_resolved: bool,
    pub confirm_seconds: f64,
    pub poll_seconds: f64,
    pub minimum_valid_coverage: f64,
}

pub(crate) struct Weather {
    pub ticks: Vec<i64>,
    pub columns: Vec<(String, Vec<Option<f64>>)>,
}

pub(crate) struct Input {
    pub ticks: Vec<i64>,
    pub columns: Vec<(String, Vec<Option<f64>>)>,
    pub weather: Option<Weather>,
}

pub(crate) struct Assessment {
    pub status: &'static str,
    pub missing_roles: Vec<String>,
    pub gate: Option<Gate>,
    pub quality: Option<FrameQuality>,
    pub summary: Option<Summary>,
    pub proof_source: Option<String>,
    pub quality_below_minimum: bool,
    pub quality_confidence: Option<f64>,
    pub proof: Option<Vec<bool>>,
}

#[derive(Debug)]
pub(crate) enum Error {
    Shape,
    ClockOrder,
    DuplicateColumn,
    Weather(weather::Error),
    Physical(physical::Error),
    Numeric(crate::openfdd_profile::error::Error),
    Summary(summary::Error),
}

impl std::fmt::Display for Error {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self {
            Self::Shape => f.write_str("scientific input shape mismatch"),
            Self::ClockOrder => f.write_str("scientific clock must be strictly increasing"),
            Self::DuplicateColumn => f.write_str("duplicate scientific role"),
            Self::Weather(error) => write!(f, "weather: {error:?}"),
            Self::Physical(error) => write!(f, "physical proof: {error}"),
            Self::Numeric(error) => write!(f, "numeric quality: {error:?}"),
            Self::Summary(error) => write!(f, "summary: {error}"),
        }
    }
}

fn known(values: &[Option<f64>]) -> bool {
    values
        .iter()
        .any(|value| value.is_some_and(|value| !value.is_nan()))
}
fn find<'a>(columns: &'a [(String, Vec<Option<f64>>)], name: &str) -> Option<&'a [Option<f64>]> {
    columns
        .iter()
        .find(|(key, _)| key == name)
        .map(|(_, values)| values.as_slice())
}
fn validate(ticks: &[i64], columns: &[(String, Vec<Option<f64>>)]) -> Result<(), Error> {
    if ticks.windows(2).any(|pair| pair[0] >= pair[1]) {
        return Err(Error::ClockOrder);
    }
    for (index, (name, values)) in columns.iter().enumerate() {
        if values.len() != ticks.len() {
            return Err(Error::Shape);
        }
        if columns[..index].iter().any(|(other, _)| other == name) {
            return Err(Error::DuplicateColumn);
        }
    }
    Ok(())
}
fn derive(columns: &mut Vec<(String, Vec<Option<f64>>)>) {
    let (Some(dry), Some(rh)) = (find(columns, DRY), find(columns, RH)) else {
        return;
    };
    let (dry, rh) = (dry.to_vec(), rh.to_vec());
    for (role, wet) in [(DEW, false), (WET, true)] {
        if find(columns, role).is_some_and(known) {
            continue;
        }
        let values = dry
            .iter()
            .zip(&rh)
            .map(|(dry, rh)| {
                if wet {
                    weather_math::wetbulb(*dry, *rh)
                } else {
                    weather_math::dewpoint(*dry, *rh)
                }
            })
            .collect();
        if let Some((_, existing)) = columns.iter_mut().find(|(name, _)| name == role) {
            *existing = values;
        } else {
            columns.push((role.into(), values));
        }
    }
}
fn prepare(input: &Input) -> Result<Evidence, Error> {
    validate(&input.ticks, &input.columns)?;
    let mut columns = input.columns.clone();
    if let Some(sidecar) = &input.weather {
        validate(&sidecar.ticks, &sidecar.columns)?;
        if !sidecar.ticks.is_empty() && !sidecar.columns.is_empty() {
            let mut sidecar_columns = sidecar.columns.clone();
            derive(&mut sidecar_columns);
            for aligned in weather::asof(&input.ticks, &sidecar.ticks, &sidecar_columns)
                .map_err(Error::Weather)?
            {
                if let Some((_, own)) = columns.iter_mut().find(|(name, _)| *name == aligned.name) {
                    if [DRY, RH, DEW, WET].contains(&aligned.name.as_str()) {
                        *own = weather::fill_owned(own, &aligned.usable).map_err(Error::Weather)?;
                    }
                } else {
                    columns.push((aligned.name, aligned.usable));
                }
            }
        }
    }
    derive(&mut columns);
    Ok(Evidence {
        rows: input.ticks.len(),
        columns,
    })
}
fn skipped(status: &'static str, missing_roles: Vec<String>) -> Assessment {
    Assessment {
        status,
        missing_roles,
        gate: None,
        quality: None,
        summary: None,
        proof_source: None,
        quality_below_minimum: false,
        quality_confidence: None,
        proof: None,
    }
}
fn quality_roles(rule: Rule, input: &Evidence) -> Vec<String> {
    let mut requested = vec![WATER];
    if !matches!(rule, Rule::Optimization) {
        requested.extend(["cooling_tower_fan_command", "supply_fan_command", WET]);
    }
    requested.extend([
        "supply_fan_operating_status",
        "fan-speed-feedback",
        "fan-current",
        "fan-power",
        "airflow-proof",
        "supply_fan_command",
    ]);
    requested.extend(physical::PROOF);
    requested.extend(physical::COMMAND);
    requested.extend([
        "compressor_operating_status",
        "equipment-enable",
        "supply_fan_operating_status",
        "supply_fan_command",
    ]);
    let mut roles = Vec::new();
    for name in requested {
        if find(&input.columns, name).is_some() && !roles.iter().any(|other| other == name) {
            roles.push(name.into());
        }
    }
    roles
}

pub(crate) fn evaluate(
    rule: Rule,
    input: &Input,
    config: &Configuration,
) -> Result<Assessment, Error> {
    let working = prepare(input)?;
    let mut missing = Vec::new();
    for role in [WATER, WET] {
        if !find(&working.columns, role).is_some_and(known) {
            missing.push(role.into());
        }
    }
    if !matches!(rule, Rule::Optimization)
        && !["cooling_tower_fan_command", "supply_fan_command"]
            .iter()
            .any(|name| find(&working.columns, name).is_some_and(known))
    {
        missing.push("cooling_tower_fan_command|cw_fan_cmd|supply_fan_command".into());
    }
    if !missing.is_empty() {
        return Ok(skipped("SKIPPED_MISSING_ROLES", missing));
    }
    let roles = quality_roles(rule, &working)
        .iter()
        .map(|role| {
            quality::assess_role(role, find(&working.columns, role).unwrap())
                .map_err(Error::Numeric)
        })
        .collect::<Result<Vec<_>, _>>()?;
    let quality = quality::assess_frame(roles, working.rows).map_err(Error::Numeric)?;
    let water_coverage = quality
        .roles
        .iter()
        .find(|role| role.role == WATER)
        .expect("required water assessed")
        .coverage;
    let required = resolved::enabled(
        config.require_run_proof,
        config.physical.require_operational_gate,
    );
    let mut gate =
        physical::gate(&working, config.poll_seconds, &config.physical).map_err(Error::Physical)?;
    if gate.missing && required {
        if let Some((values, source)) = resolved::derive(&working, config.binding_resolved) {
            let delay = config.physical.startup_delay_min * 60.0;
            let on = resolved::on(values);
            gate.active = if delay <= 0.0 {
                on
            } else {
                physical::startup(on, config.poll_seconds, delay).map_err(Error::Physical)?
            };
            gate.count = gate.active.iter().filter(|value| **value).count();
            gate.coverage = if working.rows > 0 {
                decimal::round(100.0 * (gate.count as f64 / working.rows as f64), 1)
                    .map_err(Error::Numeric)?
            } else {
                0.0
            };
            gate.missing = false;
            gate.applied = true;
            gate.source = source.into();
            gate.delay = Some(delay);
            gate.name = if delay <= 0.0 {
                Some(source.into())
            } else {
                None
            };
        }
    }
    if gate.missing {
        return Ok(skipped(
            "SKIPPED_MISSING_ROLES",
            vec!["operational-proof".into()],
        ));
    }
    if physical::equipment_off(&gate, &config.physical) {
        let mut result = skipped("SKIPPED_EQUIPMENT_OFF", vec![]);
        result.gate = Some(gate);
        return Ok(result);
    }
    let (proof, proof_source) = if required {
        let Some((values, source)) = resolved::derive(&working, config.binding_resolved) else {
            return Ok(skipped(
                "SKIPPED_NO_RUN_PROOF",
                vec!["operating_status".into()],
            ));
        };
        (Some(resolved::on(values)), Some(source.into()))
    } else {
        (None, None)
    };
    let mut raw = raw::evaluate(rule, &working, &config.raw);
    if let Some(proof) = &proof {
        for (raw, proof) in raw.iter_mut().zip(proof) {
            *raw &= *proof;
        }
    }
    let all = vec![true; working.rows];
    let index = Index::Datetime {
        ticks: input.ticks.iter().copied().map(Some).collect(),
        ticks_per_second: 1_000_000,
    };
    let summary = summary::finalize(summary::Input {
        index: &index,
        raw: &raw,
        active: gate.applied.then_some(gate.active.as_slice()),
        assessed: Some(proof.as_deref().unwrap_or(&all)),
        poll_seconds: config.poll_seconds,
        confirm_seconds: config.confirm_seconds,
    })
    .map_err(Error::Summary)?;
    let below = water_coverage < config.minimum_valid_coverage;
    let confidence = if below {
        quality.confidence.min(water_coverage)
    } else {
        quality.confidence
    };
    Ok(Assessment {
        status: summary.status,
        missing_roles: vec![],
        gate: Some(gate),
        quality: Some(quality),
        summary: Some(summary),
        proof_source,
        quality_below_minimum: below,
        quality_confidence: Some(confidence),
        proof,
    })
}
