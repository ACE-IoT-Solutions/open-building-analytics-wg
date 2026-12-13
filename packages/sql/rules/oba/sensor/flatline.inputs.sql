-- Original OBA normalized example, MIT. Provenance: rules/oba/sensor-flatline/card.yaml.
CREATE TEMP VIEW rule_history AS
SELECT *, sensor_value AS signal_value,
       sensor_value IS NOT NULL AND supply_fan_operating_status IS NOT NULL AS complete,
       FALSE AS uses_mode_delay
FROM history;
