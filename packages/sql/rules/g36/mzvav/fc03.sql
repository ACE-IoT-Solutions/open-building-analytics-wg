-- Original OBA interpretation, MIT. Provenance: rules/g36.mzvav/fc03/card.yaml.
-- Compare adjusted reference bounds after three independently complete held-time means.
CREATE TEMP VIEW stage_predicates AS
SELECT c.*, CASE WHEN predicate_ready
                 THEN m.mean - em.value > GREATEST(r.mean + er.value, o.mean + eo.value)
                 ELSE CAST(NULL AS BOOLEAN) END AS raw
FROM stage_evaluation c
LEFT JOIN stage_means m ON m.row_index = c.row_index AND m.role = 'mixed_air_temperature'
LEFT JOIN stage_means r ON r.row_index = c.row_index AND r.role = 'return_air_temperature'
LEFT JOIN stage_means o ON o.row_index = c.row_index AND o.role = 'outdoor_air_temperature_reference'
CROSS JOIN stage_rule_parameters em CROSS JOIN stage_rule_parameters er CROSS JOIN stage_rule_parameters eo
WHERE em.name = 'mixedAirError' AND er.name = 'returnAirError' AND eo.name = 'outdoorAirError';
