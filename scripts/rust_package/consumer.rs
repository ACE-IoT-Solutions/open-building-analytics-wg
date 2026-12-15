//! External artifact acceptance driver; only public crate APIs, no FDD mathematics.
use oba_rules::{apar, source_profile, Inputs, Params};
use serde_json::{json, Value};
use std::{
    collections::BTreeMap,
    io::{self, BufRead},
};
fn main() -> Result<(), Box<dyn std::error::Error>> {
    for line in io::stdin().lock().lines() {
        let request: Value = serde_json::from_str(&line?)?;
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
            println!(
                "{}",
                json!({"unavailableBeforeInput":unavailable,"sourceTypedParameterRefusals":2,"floatRoundtrip":true})
            );
            continue;
        }
        let id = request["ruleId"].as_str().ok_or("ruleId")?;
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
            output
        } else if id.starts_with("openfdd.") {
            let input = source_profile::SourceInput {
                timestamps: tokens
                    .into_iter()
                    .map(source_profile::SourceTimestamp::Utc)
                    .collect(),
                columns,
            };
            source_profile::evaluate_source_input(id, &input, Some(params))?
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
            oba_rules::evaluate(
                id,
                &Inputs {
                    timestamps,
                    columns,
                },
                &parameters,
            )?
        };
        println!(
            "{}",
            json!({"ruleId":id,"caseId":request["caseId"],"output":output})
        );
    }
    Ok(())
}
