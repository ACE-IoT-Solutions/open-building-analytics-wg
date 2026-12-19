use oba_rules::{describe, require_native};
use serde_json::Value;

#[test]
fn canonical_zone_drafts_remain_readable_and_unavailable() {
    for (id, source) in [
        (
            "openfdd.zone-co2-hi",
            include_str!("../bundle/rules/openfdd/zone-co2-hi/card.yaml"),
        ),
        (
            "openfdd.zone-rh",
            include_str!("../bundle/rules/openfdd/zone-rh/card.yaml"),
        ),
        (
            "openfdd.zone-temp-sp",
            include_str!("../bundle/rules/openfdd/zone-temp-sp/card.yaml"),
        ),
    ] {
        let expected: Value = serde_json::from_str(source).unwrap();
        let actual = describe(id).unwrap();
        assert_eq!(actual, expected);
        assert_eq!(
            actual["implementations"]["rust"]["status"],
            "not_implemented"
        );
        assert!(actual["implementations"]["rust"]["path"].is_null());
        for parameter in actual["parameters"].as_array().unwrap() {
            assert!(parameter["min"].is_null());
            assert!(parameter["max"].is_null());
            assert_eq!(parameter["domain"], "finite-binary64");
        }
        assert!(require_native(id)
            .unwrap_err()
            .starts_with("not_implemented:"));
    }
}
