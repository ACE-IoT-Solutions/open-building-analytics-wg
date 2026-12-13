-- Original OBA interpretation, MIT. Provenance: rules/g36.mzvav/fc04/card.yaml.
CREATE TEMP VIEW rule_history AS
SELECT *, operating_state AS signal_value,
       operating_state IN (1, 2, 3, 4, 5)
       AND supply_fan_operating_status IS NOT NULL
       AND zone_group_mode_last_changed_at IS NOT NULL
       AND zone_group_mode_last_changed_at <= EXTRACT(EPOCH FROM timestamp_utc) AS complete,
       TRUE AS uses_mode_delay
FROM history;
