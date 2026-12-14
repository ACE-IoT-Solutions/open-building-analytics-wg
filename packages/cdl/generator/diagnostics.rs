//! Presentation names and optional card-expression projections. No additional predicates.
use super::expression::{lower, Context};
use crate::graph::Graph;
use serde_json::Value;
pub fn extra(g: &mut Graph, card: &Value, ctx: &Context, basic: &str) -> Result<(), String> {
    if card["id"] != "g36.mzvav.fc06" {
        return Ok(());
    }
    let expr = &card["logic"]["expression"];
    let residual = &expr["args"][0]["args"][0];
    for (name, node) in [
        (
            "temperatureSeparation",
            &card["pipeline"]["inputEligibility"]["args"][0]["args"][0],
        ),
        ("estimatedOutdoorAirFraction", &residual["args"][0]),
        ("minimumOutdoorAirFraction", &residual["args"][1]),
        ("inputEligibility", &card["pipeline"]["inputEligibility"]),
    ] {
        let signal = lower(g, node, ctx)?;
        let mut valid = g.and(basic, &signal.valid);
        if name == "minimumOutdoorAirFraction" {
            for index in [2, 3] {
                let domain = lower(g, &card["pipeline"]["inputEligibility"]["args"][index], ctx)?;
                valid = g.and(&valid, &domain.value);
            }
        }
        let value = if signal.boolean {
            g.real(&signal.value)
        } else {
            signal.value
        };
        g.output(&format!("extra_{name}"), &value, false);
        g.output(&format!("extra_valid_{name}"), &valid, true);
    }
    Ok(())
}
pub fn name(role: &str) -> Option<&'static str> {
    Some(match role {
        "mixed_air_temperature" => "averagedMixedAirTemperature",
        "return_air_temperature" => "averagedReturnAirTemperature",
        "outdoor_air_temperature_reference" => "averagedOutdoorAirTemperature",
        "discharge_air_temperature" => "averagedSupplyAirTemperature",
        "cooling_coil_entering_air_temperature_reference" => {
            "averagedCoolingCoilEnteringAirTemperatureReference"
        }
        "cooling_coil_leaving_air_temperature_reference" => {
            "averagedCoolingCoilLeavingAirTemperatureReference"
        }
        "heating_coil_entering_air_temperature_reference" => {
            "averagedHeatingCoilEnteringAirTemperatureReference"
        }
        "heating_coil_leaving_air_temperature_reference" => {
            "averagedHeatingCoilLeavingAirTemperatureReference"
        }
        _ => return None,
    })
}

pub fn ports(case: &Value) -> Vec<(String, String, Option<String>)> {
    let mut diagnostic_ports = vec![];
    if case["generated"] == true {
        if let Some(windows) = case["card"]["pipeline"]["smoothing"]["windows"].as_array() {
            for w in windows {
                let role = w["role"].as_str().unwrap();
                if let Some(name) = name(role) {
                    diagnostic_ports.push((
                        name.to_owned(),
                        format!("processed_{role}"),
                        Some(format!("processed_valid_{role}")),
                    ));
                }
            }
            diagnostic_ports.push((
                "modeSuppressed".into(),
                "modeSuppressed".into(),
                Some("modeSuppressedValid".into()),
            ));
            diagnostic_ports.push(("testModeActive".into(), "testActive".into(), None));
            if case["ruleId"] == "g36.mzvav.fc06" {
                for name in [
                    "temperatureSeparation",
                    "estimatedOutdoorAirFraction",
                    "minimumOutdoorAirFraction",
                    "inputEligibility",
                ] {
                    diagnostic_ports.push((
                        name.to_owned(),
                        format!("extra_{name}"),
                        Some(format!("extra_valid_{name}")),
                    ));
                }
            }
        }
    }
    if case["generated"] == true && case["card"]["pipeline"]["smoothing"]["windows"].is_null() {
        let id = case["ruleId"].as_str().unwrap();
        if id.ends_with("fc01") {
            diagnostic_ports.push((
                "averagedPressure".into(),
                "processedPressure".into(),
                Some("legacyMeanValid".into()),
            ));
            diagnostic_ports.push((
                "rawInstant".into(),
                "rawInstant".into(),
                Some("legacyCurrentValid".into()),
            ));
        } else {
            let (name, port) = if id.ends_with("fc04") {
                ("transitionCount", "transitionCount")
            } else {
                ("rollingRange", "pastRange")
            };
            diagnostic_ports.push((name.into(), port.into(), Some("legacyMeanValid".into())));
        }
        if !id.ends_with("flatline") {
            diagnostic_ports.push((
                "modeSuppressed".into(),
                "modeSuppressed".into(),
                Some("modeSuppressedValid".into()),
            ));
            diagnostic_ports.push(("testModeActive".into(), "testActive".into(), None));
        }
    }
    diagnostic_ports
}
