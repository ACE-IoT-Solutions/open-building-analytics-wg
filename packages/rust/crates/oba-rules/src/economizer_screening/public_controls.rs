use super::*;
use serde_json::json;
#[test]
fn immutable_identity_checks_all_execution_metadata() {
    for n in 1..=6 {
        let id = format!("openfdd.econ-{n}");
        let t = trusted_rule(&id).unwrap();
        let card = json!({"id":id,"family":"openfdd","specVersion":"0.4.0",
            "pipeline":{"economizerScreening":{"profileId":PROFILE_ID,"sourceId":t["sourceId"],"pollSecondsParameter":"pollSeconds"}},
            "roles":t["roles"],"parameters":t["parameters"],"logic":{"kind":"procedural","steps":t["steps"]}});
        check_identity(&card, t).unwrap();
        for field in [
            "id",
            "family",
            "specVersion",
            "pipeline",
            "roles",
            "parameters",
            "logic",
        ] {
            let mut altered = card.clone();
            altered[field] = Value::Null;
            assert_eq!(
                check_identity(&altered, t).unwrap_err().code,
                "invalid_card"
            );
        }
        for field in ["profileId", "sourceId", "pollSecondsParameter"] {
            let mut altered = card.clone();
            altered["pipeline"]["economizerScreening"][field] = json!("wrong");
            assert_eq!(
                check_identity(&altered, t).unwrap_err().code,
                "invalid_card"
            );
        }
        let mut altered = card.clone();
        altered["logic"]["steps"] = json!([]);
        assert_eq!(check_identity(&altered, t).unwrap_err().path, "/card/logic");
    }
}
