//! External artifact acceptance driver; only public crate APIs, no FDD mathematics.
use oba_rules::{apar, source_profile, Inputs, Params};
use serde_json::{json, Value};
use std::{
    collections::BTreeMap,
    io::{self, BufRead},
};
fn main() -> Result<(), Box<dyn std::error::Error>> {
    for line in io::stdin().lock().lines() {
        let line = line?;
        let raw: BTreeMap<String, Box<serde_json::value::RawValue>> = serde_json::from_str(&line)?;
        let request: Value = serde_json::from_str(&line)?;
        if request["metadata"] == true {
            println!("{}", serde_json::to_string(&oba_rules::metadata())?);
            continue;
        }
        if request["guards"] == true {
            let mut unavailable = 0;
            for card in oba_rules::metadata() {
                if card["implementations"]["rust"]["status"] == "not_implemented" {
                    let id = card["id"].as_str().unwrap();
                    let invalid = Inputs {
                        timestamps: vec![f64::NAN],
                        columns: BTreeMap::new(),
                    };
                    let error = oba_rules::evaluate(id, &invalid, &Params::new()).unwrap_err();
                    assert!(error.starts_with("not_implemented:"));
                    unavailable += 1;
                }
            }
            let empty = source_profile::SourceInput {
                timestamps: vec![],
                columns: BTreeMap::new(),
            };
            for params in [
                "{\"confirmationSeconds\":1e400}",
                "{\"confirmationSeconds\":true}",
            ] {
                let raw: Value = serde_json::from_str(params)?;
                let error =
                    source_profile::evaluate_source_input("openfdd.fc1", &empty, Some(&raw))
                        .unwrap_err();
                assert_eq!(error.code, "invalid_parameter");
            }
            let precise: Value = serde_json::from_str("0.30000000000000004")?;
            assert_eq!(
                precise.as_f64().unwrap().to_bits(),
                0.30000000000000004_f64.to_bits()
            );
            let mut completed = 0;
            for card in oba_rules::metadata()
                .into_iter()
                .filter(|card| card["pipeline"].get("aircx").is_some())
            {
                let id = card["id"].as_str().unwrap();
                oba_rules::require_native(id)?;
                let invalid = Inputs {
                    timestamps: vec![f64::NAN],
                    columns: BTreeMap::new(),
                };
                let params = BTreeMap::from([("unknown".to_owned(), -1.0)]);
                assert!(oba_rules::evaluate(id, &invalid, &params)
                    .unwrap_err()
                    .starts_with("batch_only:"));
                assert!(oba_rules::RuleState::new(id, &params)
                    .err()
                    .unwrap()
                    .starts_with("batch_only:"));
                let failure: Value = serde_json::from_str(
                    &oba_rules::aircx::validate_configuration_json(id, "bad JSON"),
                )?;
                assert_eq!(
                    failure,
                    json!({"error":{"code":"invalid_shape","path":"/request"}})
                );
                completed += 1;
            }
            assert_eq!(completed, 17);
            let mut economizers = 0;
            for (id, code) in [
                ("g36.mzvav.fc01", "unknown_rule"),
                ("g36.fcu.fc01", "not_implemented"),
                ("unknown.economizer", "unknown_rule"),
            ] {
                let failure = oba_rules::economizer_screening::preflight_request(id, &Value::Null)
                    .unwrap_err();
                assert_eq!(
                    (failure.code.as_str(), failure.path.as_str()),
                    (code, "/ruleId")
                );
                assert_eq!(failure.sqlstate, None);
            }
            for card in oba_rules::metadata()
                .into_iter()
                .filter(|card| card["pipeline"].get("economizerScreening").is_some())
            {
                let id = card["id"].as_str().unwrap();
                if oba_rules::require_native(id).is_err() {
                    continue;
                }
                let invalid = Inputs {
                    timestamps: vec![f64::NAN],
                    columns: BTreeMap::new(),
                };
                assert!(oba_rules::evaluate(id, &invalid, &Params::new())
                    .unwrap_err()
                    .starts_with("batch_only:"));
                assert!(oba_rules::RuleState::new(id, &Params::new())
                    .err()
                    .unwrap()
                    .starts_with("batch_only:"));
                let error = oba_rules::economizer_screening::evaluate(
                    id,
                    &Value::Null,
                    Some(&Value::Bool(false)),
                    &Value::Null,
                    None,
                )
                .unwrap_err();
                assert_eq!(error.code, "invalid_parameter");
                let request = json!({"params":false,"economizerBinding":null,"frame":"bad"});
                assert_eq!(
                    oba_rules::economizer_screening::preflight_request(id, &request)
                        .unwrap_err()
                        .code,
                    "invalid_parameter"
                );
                economizers += 1;
            }
            println!(
                "{}",
                json!({"unavailableBeforeInput":unavailable,"sourceTypedParameterRefusals":2,"floatRoundtrip":true,"completedWindowBatchGuards":completed,"economizerBatchAndConfigurationGuards":economizers})
            );
            continue;
        }
        let id = request["ruleId"].as_str().ok_or("ruleId")?;
        if let Some(configuration) = request.get("scheduleRuntimeRequest") {
            let raw = configuration.as_str().ok_or("literal schedule request")?;
            let output = oba_rules::schedule_runtime::evaluate_request(id, raw)
                .unwrap_or_else(|error| {
                    let echo = oba_rules::json_transport::from_str(raw).ok();
                    let source = echo.as_ref().and_then(|v| v.get("ruleId")).and_then(Value::as_str);
                    error.envelope(source)
                });
            println!("{}", json!({"ruleId":id,"caseId":request["caseId"],"output":output}));
            continue;
        }
        if let Some(configuration) = raw.get("resetTrimRequest") {
            let output = oba_rules::reset_trim::evaluate_request(id, configuration.get())
                .unwrap_or_else(|error| error.envelope());
            println!(
                "{}",
                json!({"ruleId":id,"caseId":request["caseId"],"output":output})
            );
            continue;
        }
        if let Some(configuration) = request.get("vpaccRequest") {
            let output = oba_rules::vpacc::evaluate_request(id, &configuration.to_string())
                .unwrap_or_else(|error| error.envelope());
            println!(
                "{}",
                json!({"ruleId":id,"caseId":request["caseId"],"output":output})
            );
            continue;
        }
        if let Some(configuration) = request.get("economizerRequest") {
            let output = match oba_rules::economizer_screening::evaluate_request(id, configuration)
            {
                Ok(output) => output,
                Err(error) => json!({"error":error.envelope()}),
            };
            println!(
                "{}",
                json!({"ruleId":id,"caseId":request["caseId"],"output":output})
            );
            continue;
        }
        if let Some(configuration) = request.get("aircxRequest") {
            let output = oba_rules::aircx::evaluate_condition(
                id,
                &configuration["frame"],
                configuration.get("parameters"),
                &configuration["aircx_binding"],
            )?;
            println!(
                "{}",
                json!({"ruleId":id,"caseId":request["caseId"],"output":output})
            );
            continue;
        }
        let params = &request["params"];
        let columns: BTreeMap<String, Vec<Value>> =
            serde_json::from_value(request["columns"].clone())?;
        let tokens: Vec<String> = serde_json::from_value(request["timestampsUtc"].clone())?;
        let output = if id.starts_with("apar.") {
            let input = apar::transport::from_utc_tokens(&tokens, columns)?;
            let overrides = serde_json::from_value(params.clone())?;
            let raw = apar::evaluate(id, &input, &overrides, &request["aparBinding"])?;
            let prepared = apar::PreparedAparInput::new(input);
            let output = prepared.evaluate(id, &overrides, &request["aparBinding"])?;
            assert_eq!(
                serde_json::to_string(&raw)?,
                serde_json::to_string(&output)?
            );
            serde_json::to_value(output)?
        } else if !request["screeningBinding"].is_null() {
            let input = oba_rules::screening_profile::ScreeningInput {
                timestamps: tokens
                    .into_iter()
                    .map(oba_rules::screening_profile::ScreeningTimestamp::Utc)
                    .collect(),
                columns,
            };
            oba_rules::screening_profile::evaluate_exact(
                id,
                &input,
                Some(params),
                &request["screeningBinding"],
            )?
        } else if id.starts_with("openfdd.") {
            let input = source_profile::SourceInput {
                timestamps: tokens
                    .into_iter()
                    .map(source_profile::SourceTimestamp::Utc)
                    .collect(),
                columns,
            };
            serde_json::to_value(source_profile::evaluate_source_input(
                id,
                &input,
                Some(params),
            )?)?
        } else {
            let timestamps = tokens
                .iter()
                .map(|text| {
                    let time = chrono::DateTime::parse_from_rfc3339(text)?;
                    Ok(time.timestamp() as f64 + f64::from(time.timestamp_subsec_nanos()) / 1e9)
                })
                .collect::<Result<Vec<_>, chrono::ParseError>>()?;
            let columns = columns
                .into_iter()
                .map(|(name, cells)| (name, cells.iter().map(Value::as_f64).collect()))
                .collect();
            let parameters: Params = serde_json::from_value(params.clone())?;
            serde_json::to_value(oba_rules::evaluate(
                id,
                &Inputs {
                    timestamps,
                    columns,
                },
                &parameters,
            )?)?
        };
        println!(
            "{}",
            json!({"ruleId":id,"caseId":request["caseId"],"output":output})
        );
    }
    Ok(())
}
