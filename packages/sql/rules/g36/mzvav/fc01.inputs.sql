-- Original OBA interpretation, MIT. Provenance: rules/g36.mzvav/fc01/card.yaml.
CREATE TEMP VIEW rule_history AS
SELECT *, discharge_air_static_pressure AS signal_value,
       discharge_air_static_pressure IS NOT NULL
       AND discharge_air_static_pressure_setpoint IS NOT NULL
       AND supply_fan_speed_command IS NOT NULL
       AND supply_fan_operating_status IS NOT NULL
       AND zone_group_mode_last_changed_at IS NOT NULL
       AND zone_group_mode_last_changed_at <= EXTRACT(EPOCH FROM timestamp_utc) AS complete,
       TRUE AS uses_mode_delay
FROM history;
