-- Original OBA interpretation, MIT. Provenance: rules/g36.mzvav/fc09/card.yaml.
-- Independent OAT mean versus CURRENT own-AHU setpoint; no SAT/MAT measurement is required.
CREATE TEMP VIEW stage_predicates AS
SELECT c.*, CASE WHEN predicate_ready
                 THEN o.mean - eo.value > sp.value - rise.value + es.value
                 ELSE CAST(NULL AS BOOLEAN) END AS raw
FROM stage_evaluation c
LEFT JOIN stage_means o ON o.row_index = c.row_index AND o.role = 'outdoor_air_temperature_reference'
LEFT JOIN stage_observations sp ON sp.row_index = c.row_index AND sp.role = 'discharge_air_temperature_setpoint'
CROSS JOIN stage_rule_parameters eo CROSS JOIN stage_rule_parameters es CROSS JOIN stage_rule_parameters rise
WHERE eo.name = 'outdoorAirError' AND es.name = 'supplyAirError' AND rise.name = 'supplyFanTemperatureRise';
