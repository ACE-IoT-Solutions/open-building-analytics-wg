use super::*;

#[test]
fn csv_identity_tokens_reach_native_source_guard() {
    for labels in [["AHU-A", "AHU-B"], ["01", "1"]] {
        let path = std::env::temp_dir().join(format!("oba-source-identity-{}.csv", process::id()));
        fs::write(&path, format!("timestamp_utc,equipment_id,discharge_air_static_pressure,discharge_air_static_pressure_setpoint,supply_fan_speed_command\n2026-01-01T00:00:00Z,{},200,250,100\n2026-01-01T00:05:00Z,{},200,250,100\n", labels[0], labels[1])).unwrap();
        let input = read_source(&path).unwrap();
        fs::remove_file(path).unwrap();
        assert_eq!(
            input.columns["equipment_id"],
            vec![json!(labels[0]), json!(labels[1])]
        );
        let failure = oba_rules::source_profile::evaluate_source_input("openfdd.fc1", &input, None)
            .unwrap_err();
        assert_eq!(failure.code, "invalid_input");
        assert_eq!(failure.path, "/columns/equipment_id");
    }
}
