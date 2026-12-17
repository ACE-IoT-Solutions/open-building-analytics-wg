//! Full typed native scientific fold; only our handwritten helpers are called.
use super::{input::History, parameters::Parameters, Error, Result, PROFILE};
use crate::cw3_primary_candidate::{engine, physical, quality, raw, summary, time};
use serde_json::{json, Value};
fn quality(value: quality::FrameQuality) -> Value {
    let roles: Vec<_> = value
        .roles
        .into_iter()
        .map(|r| {
            json!({"role":r.role,"valid":r.valid,
        "reasons":r.reasons,"good":r.good,"bad":r.bad,"coverage":r.coverage,
        "reasonCounts":r.reason_counts,"first":r.first,"last":r.last,"confidence":r.confidence})
        })
        .collect();
    json!({"roles":roles,"good":value.good,"bad":value.bad,"coverage":value.coverage,
        "reasonCounts":value.reason_counts,"first":value.first,"last":value.last,"confidence":value.confidence})
}
fn summary(value: summary::Summary) -> (Value, Value, Value) {
    let result = json!({"status":value.status,"tupleFaultHours":value.tuple_fault_hours,
        "displayFaultHours":value.fault_hours,"displayFaultPct":value.fault_pct,
        "sampleCount":value.sample_count,"faultSampleCount":value.fault_sample_count,
        "activeSampleCount":value.active_sample_count,"totalSampleCount":value.total_sample_count,
        "activeHours":value.active_hours_metric,"notes":value.notes});
    (json!(value.raw), json!(value.confirmed), result)
}
fn error(value: engine::Error) -> Error {
    match value {
        engine::Error::Physical(physical::Error::InfiniteInteger) => {
            let mut error = Error::new(
                "source_execution",
                "/parameterization/overrides",
                "Source physical startup cannot form an infinite row threshold.",
            );
            error.source_type = Some("OverflowError");
            error
        }
        other => Error::new(
            "internal_invariant",
            "",
            &format!("Unexpected typed scientific invariant: {other}"),
        ),
    }
}
pub(super) fn evaluate(selector: &str, history: History, parameters: Parameters) -> Result<Value> {
    let source = match selector {
        "openfdd.cw-apr-1" => "CW-APR-1",
        "openfdd.cw-fan-1" => "CW-FAN-1",
        "openfdd.cw-opt-1" => "CW-OPT-1",
        _ => {
            return Err(Error::new(
                "rule_identity",
                "",
                "Expected an exact primary CW3 selector.",
            ))
        }
    };
    let rule = raw::Rule::from_source_id(source).ok_or_else(|| {
        Error::new(
            "internal_invariant",
            "",
            "Compiled source identity differs.",
        )
    })?;
    let index = time::Index::Datetime {
        ticks: history.ticks.iter().copied().map(Some).collect(),
        ticks_per_second: 1_000_000,
    };
    let held = time::held_seconds(&index)
        .map_err(|_| Error::new("internal_invariant", "", "Qualified clock owner failed."))?
        .unwrap_or_default();
    let input = engine::Input {
        ticks: history.ticks,
        columns: history.columns,
        weather: Some(engine::Weather {
            ticks: history.weather_ticks,
            columns: history.weather,
        }),
    };
    let config = engine::Configuration {
        raw: raw::Parameters {
            approach_max: parameters.approach_max,
            cw_approach: parameters.cw_approach,
            excess_beyond_approach: parameters.excess,
            cw_slack: parameters.slack,
        },
        physical: physical::Parameters {
            require_operational_gate: parameters.require_operational,
            startup_delay_min: parameters.startup_minutes,
            minimum_active_coverage_pct: parameters.minimum_active_pct,
        },
        require_run_proof: Some(parameters.require_run_proof),
        binding_resolved: history.binding_resolved,
        confirm_seconds: parameters.confirm_seconds,
        poll_seconds: parameters.poll,
        minimum_valid_coverage: parameters.minimum_valid,
    };
    let assessed = engine::evaluate(rule, &input, &config).map_err(error)?;
    let active = assessed.gate.as_ref().map(|gate| gate.active.clone());
    let gate=assessed.gate.map(|gate|json!({"kind":"hydronic_flow","applied":gate.applied,
        "source":gate.source,"activeSampleCount":gate.count,"activeCoveragePct":gate.coverage,"startupSeconds":gate.delay}));
    let (raw, confirmed, summary) =
        assessed
            .summary
            .map(summary)
            .unwrap_or((Value::Null, Value::Null, Value::Null));
    Ok(
        json!({"profileId":PROFILE,"ruleId":selector,"equipmentId":history.equipment,
        "status":assessed.status,"missingRoles":assessed.missing_roles,"timestampUtc":history.stamps,
        "raw":raw,"confirmed":confirmed,"physicalActive":active,"resolvedProof":assessed.proof,
        "heldSeconds":held,"summary":summary,"quality":assessed.quality.map(quality),"gate":gate,
        "proofSource":assessed.proof_source,"qualityBelowMinimum":assessed.quality_below_minimum,
        "qualityConfidence":assessed.quality_confidence}),
    )
}
