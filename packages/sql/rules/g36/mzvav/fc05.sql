-- Original OBA interpretation, MIT. Provenance: rules/g36.mzvav/fc05/card.yaml.
-- State1 eligibility and independent current/window validity come from native shared stages.
CREATE TEMP VIEW stage_predicates AS
SELECT c.*, CASE WHEN predicate_ready
                 THEN s.mean + es.value <= m.mean - em.value + rise.value
                 ELSE CAST(NULL AS BOOLEAN) END AS raw
FROM stage_evaluation c
LEFT JOIN stage_means s ON s.row_index = c.row_index AND s.role = 'discharge_air_temperature'
LEFT JOIN stage_means m ON m.row_index = c.row_index AND m.role = 'mixed_air_temperature'
CROSS JOIN stage_rule_parameters es CROSS JOIN stage_rule_parameters em CROSS JOIN stage_rule_parameters rise
WHERE es.name = 'supplyAirError' AND em.name = 'mixedAirError' AND rise.name = 'supplyFanTemperatureRise';
