//! Evidence from the existing native fold; no predicate is evaluated here.
use super::{
    binding::{BINDINGS_SHA256, PROFILE_ID},
    clock,
    error::{Error, Result},
    input::History,
    literals::{Kind, Literal},
    parameters::Parameters,
};
use serde_json::{json, Map, Value};
use std::collections::BTreeSet;
pub(crate) struct Capture<'a> {
    pub profile: &'a Value,
    pub history: &'a History,
    pub p: &'a Parameters,
    pub fans: &'a [Option<bool>],
    pub proven: &'a [bool],
    pub active: &'a [bool],
    pub ready: Option<&'a [bool]>,
    pub holds: &'a [i128],
    pub derived: Map<String, Value>,
    pub summary: Value,
}
fn flags(values: &[bool]) -> Vec<f64> {
    values.iter().map(|v| if *v { 1.0 } else { 0.0 }).collect()
}
fn kind(literal: &Literal) -> &'static str {
    match literal.kind {
        Kind::Integer => "integer",
        Kind::Bigint => "bigint",
        Kind::Numeric => "numeric",
    }
}
pub(crate) fn evidence(c: Capture<'_>) -> Result<(Value, Value)> {
    let roles: Vec<_> = c.profile["requiredColumns"]
        .as_array()
        .expect("roles")
        .iter()
        .chain(c.profile["optionalColumns"].as_array().expect("roles"))
        .map(|v| v.as_str().expect("role"))
        .collect();
    let mut diagnostics = c.derived;
    let mut wire_series = Map::new();
    for role in roles {
        diagnostics.insert(
            format!("wire.{role}"),
            json!(c.history.rows.iter().map(|r| r[role]).collect::<Vec<_>>()),
        );
        wire_series.insert(role.into(), json!(format!("wire.{role}")));
    }
    diagnostics.insert(
        "ownFanOn".into(),
        json!(c
            .fans
            .iter()
            .map(|v| v.map(|f| if f { 1.0 } else { 0.0 }))
            .collect::<Vec<_>>()),
    );
    diagnostics.insert("resolvedRunProof".into(), json!(flags(c.proven)));
    diagnostics.insert("proofActive".into(), json!(flags(c.active)));
    diagnostics.insert(
        "rowReady".into(),
        match c.ready {
            None => json!(vec![None::<f64>; c.fans.len()]),
            Some(v) => json!(flags(v)),
        },
    );
    diagnostics.insert(
        "clockHeldSeconds".into(),
        json!(c
            .history
            .intervals
            .iter()
            .map(|(t, _)| clock::exact_ratio(*t, 1_000_000))
            .collect::<Result<Vec<_>>>()?),
    );
    diagnostics.insert(
        "heldSeconds".into(),
        json!(c
            .holds
            .iter()
            .map(|t| clock::exact_ratio(*t, 1_000_000))
            .collect::<Result<Vec<_>>>()?),
    );
    let coalesced: BTreeSet<String> = c
        .history
        .rows
        .iter()
        .flat_map(|r| {
            r.trace
                .borrow()
                .as_ref()
                .map(|t| t.keys().cloned().collect::<Vec<_>>())
                .unwrap_or_default()
        })
        .collect();
    if !coalesced.iter().all(|role| {
        c.profile["coalesceZero"]
            .as_array()
            .expect("coalesce policy")
            .iter()
            .any(|v| v.as_str() == Some(role.as_str()))
    }) {
        return Err(Error::new(
            "invalid_diagnostic_provenance",
            "Captured fallback outside immutable source contract",
        ));
    }
    let mut provenance = Map::new();
    for role in coalesced {
        let entries: Vec<_> = c
            .history
            .rows
            .iter()
            .map(|r| {
                r.trace
                    .borrow()
                    .as_ref()
                    .and_then(|t| t.get(&role).copied())
            })
            .collect();
        diagnostics.insert(
            format!("effective.{role}"),
            json!(entries.iter().map(|e| e.map(|v| v.0)).collect::<Vec<_>>()),
        );
        provenance.insert(
            role,
            json!(entries
                .iter()
                .map(|e| e.map_or("not_evaluated", |v| v.1))
                .collect::<Vec<_>>()),
        );
    }
    let declared: BTreeSet<_> = c.profile["parameters"]
        .as_object()
        .expect("params")
        .values()
        .map(|v| v["wireKey"].as_str().expect("wire"))
        .collect();
    let mut wire = Map::new();
    for (key, value) in &c.p.wire {
        if !declared.contains(key.as_str()) {
            continue;
        }
        let l = Literal::from_f64(*value)?;
        wire.insert(
            key.clone(),
            json!({"value":value,"literalText":l.text,"literalKind":kind(&l)}),
        );
    }
    let threshold = &c.p.confirmation_literal;
    let mut fixed_literals = json!({"fanProofThreshold":0.05,"clockMaxGapSeconds":3600.0});
    if c.profile["sourceRuleId"] == "FC4" {
        fixed_literals.as_object_mut().expect("literals").extend(json!({"modeMaxAgeSeconds":3600.0,"hourBucketSeconds":3600.0,"coolingStateThreshold":0.1,"damperStateThreshold":0.5,"heatingStateThreshold":0.0}).as_object().expect("literals").clone());
    }
    if !c.profile["coalesceZero"]
        .as_array()
        .expect("coalesce policy")
        .is_empty()
    {
        fixed_literals["sourceCoalesceZero"] = json!(0.0);
    }
    let mut execution = json!({"version":"oba-source-execution-v1","profileId":PROFILE_ID,"adapterId":"oba-si-to-openfdd-16b34032-v1","sourceCommit":"16b34032255f76fc4ff527c094c1b63f6f7085bd","registrySha256":BINDINGS_SHA256,
 "clockMicroseconds":c.history.ticks.iter().map(ToString::to_string).collect::<Vec<_>>(),"clockUnixSecondsFloat64Hex":c.history.ticks.iter().map(|t|clock::exact_ratio(*t,1_000_000).map(|v|format!("{:016x}",v.to_bits()))).collect::<Result<Vec<_>>>()?,
 "explicitCanonicalOverrideKeys":c.p.explicit_canonical,"explicitWireOverrideKeys":c.p.explicit_wire,"pollSeconds":c.p.poll_seconds,"pollSecondsExplicit":c.p.explicit_canonical.iter().any(|v|v=="pollSeconds"),"wireParameters":wire,
 "confirmationThreshold":{"value":c.p.effective_confirmation_seconds,"literalText":threshold.text,"literalKind":kind(threshold)},"fixedConstants":c.p.fixed_constants,"fixedSourceLiterals":fixed_literals,"wireInputSeries":wire_series,"operandProvenance":provenance});
    for (key, value) in c.summary.as_object().expect("summary capture") {
        execution[key] = value.clone();
    }
    Ok((Value::Object(diagnostics), execution))
}
