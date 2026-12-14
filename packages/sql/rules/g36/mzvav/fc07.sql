-- Original OBA interpretation, MIT. Provenance: rules/g36.mzvav/fc07/card.yaml.
-- Independently PROCESSED supply temperature; CURRENT setpoint and percent command.
CREATE TEMP VIEW fc07_operands AS
SELECT c.*, s.mean AS supply_mean, sp.value AS current_setpoint,
       h.value AS current_heating_command, e.value AS supply_error, f.value AS full_heating,
       CASE WHEN NOT predicate_ready THEN CAST(NULL AS BOOLEAN)
            ELSE h.value >= 0 AND h.value <= 100 END AS eligible
FROM stage_evaluation c
LEFT JOIN stage_means s ON s.row_index = c.row_index AND s.role = 'discharge_air_temperature'
LEFT JOIN stage_observations sp ON sp.row_index = c.row_index AND sp.role = 'discharge_air_temperature_setpoint'
LEFT JOIN stage_observations h ON h.row_index = c.row_index AND h.role = 'heating_valve_position_command'
CROSS JOIN stage_rule_parameters e CROSS JOIN stage_rule_parameters f
WHERE e.name = 'supplyAirError' AND f.name = 'fullHeatingCommand';

-- Invalid finite commands are unassessed, never healthy; no clipping or 0–1 inference.
CREATE TEMP VIEW stage_predicates AS
SELECT *, CASE WHEN eligible IS TRUE
            THEN supply_mean < current_setpoint - supply_error AND current_heating_command >= full_heating
            ELSE CAST(NULL AS BOOLEAN) END AS raw
FROM fc07_operands;
