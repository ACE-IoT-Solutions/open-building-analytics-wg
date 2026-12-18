CREATE TEMP TABLE aircx_parent_preliminary AS
SELECT p.*, config.group_id,
       CASE WHEN p.proof_state = 'unknown' THEN 'unknown'
            WHEN p.proof_state = 'off' AND config.group_id <> 'airside' THEN 'excluded'
            WHEN p.required_unknown THEN 'unknown'
            WHEN config.group_id = 'hot-water' AND NOT (
                     min_lp.wire_value < p.loop_pressure AND p.loop_pressure < max_lp.wire_value
                 AND min_sw.wire_value < p.supply_water_temperature
                     AND p.supply_water_temperature < max_sw.wire_value
                 AND min_rw.wire_value < p.return_water_temperature
                     AND p.return_water_temperature < max_rw.wire_value) THEN 'excluded'
            WHEN config.group_id = 'economizer' AND NOT (
                     min_o.wire_value < p.outdoor_temperature
                     AND p.outdoor_temperature < max_o.wire_value
                 AND min_r.wire_value < p.return_temperature
                     AND p.return_temperature < max_r.wire_value
                 AND min_m.wire_value < p.mixed_temperature
                     AND p.mixed_temperature < max_m.wire_value) THEN 'excluded'
            ELSE 'eligible' END AS preliminary_state,
       CASE WHEN p.proof_state = 'unknown' THEN p.proof_reason
            WHEN p.proof_state = 'off' AND config.group_id <> 'airside' THEN 'proof_off'
            WHEN p.arithmetic_failed THEN 'arithmetic_unavailable'
            WHEN p.required_unknown THEN 'missing_evidence'
            ELSE CAST(NULL AS TEXT) END AS preliminary_reason
FROM aircx_parent_sources p
CROSS JOIN aircx_condition config
LEFT JOIN aircx_parameter_wire min_lp ON min_lp.name = 'minimumLoopPressure'
LEFT JOIN aircx_parameter_wire max_lp ON max_lp.name = 'maximumLoopPressure'
LEFT JOIN aircx_parameter_wire min_sw ON min_sw.name = 'minimumSupplyWaterTemperature'
LEFT JOIN aircx_parameter_wire max_sw ON max_sw.name = 'maximumSupplyWaterTemperature'
LEFT JOIN aircx_parameter_wire min_rw ON min_rw.name = 'minimumReturnWaterTemperature'
LEFT JOIN aircx_parameter_wire max_rw ON max_rw.name = 'maximumReturnWaterTemperature'
LEFT JOIN aircx_parameter_wire min_o ON min_o.name = 'minimumOutdoorTemperature'
LEFT JOIN aircx_parameter_wire max_o ON max_o.name = 'maximumOutdoorTemperature'
LEFT JOIN aircx_parameter_wire min_r ON min_r.name = 'minimumReturnTemperature'
LEFT JOIN aircx_parameter_wire max_r ON max_r.name = 'maximumReturnTemperature'
LEFT JOIN aircx_parameter_wire min_m ON min_m.name = 'minimumMixedTemperature'
LEFT JOIN aircx_parameter_wire max_m ON max_m.name = 'maximumMixedTemperature';

CREATE TEMP TABLE aircx_parent_separation AS
SELECT p.*, CASE WHEN p.group_id = 'economizer' AND p.preliminary_state = 'eligible'
                 THEN oba_fcu_primitive.op_sub(p.outdoor_temperature, p.return_temperature)
                 ELSE CAST(NULL AS DOUBLE PRECISION) END AS separation
FROM aircx_parent_preliminary p;

CREATE TEMP TABLE aircx_current_parent AS
SELECT p.*,
       CASE WHEN p.group_id = 'economizer' AND p.preliminary_state = 'eligible'
                      AND (oba_fcu_primitive.finite_value(p.separation) IS NOT TRUE) THEN 'unknown'
            WHEN p.group_id = 'economizer' AND p.preliminary_state = 'eligible'
                      AND ABS(p.separation) < separation_limit.wire_value THEN 'excluded'
            ELSE p.preliminary_state END AS parent_state,
       CASE WHEN p.group_id = 'economizer' AND p.preliminary_state = 'eligible'
                      AND (oba_fcu_primitive.finite_value(p.separation) IS NOT TRUE)
                 THEN 'arithmetic_unavailable'
            WHEN p.group_id = 'economizer' AND p.preliminary_state = 'eligible'
                      AND ABS(p.separation) < separation_limit.wire_value
                 THEN 'global_outside_envelope'
            WHEN p.preliminary_state = 'excluded' AND p.preliminary_reason IS NULL
                 THEN 'global_outside_envelope'
            ELSE p.preliminary_reason END AS parent_reason
FROM aircx_parent_separation p
LEFT JOIN aircx_parameter_wire separation_limit ON separation_limit.name = 'minimumTemperatureSeparation';

CREATE TEMP TABLE aircx_current_unavailable AS
SELECT p.row_ordinal, p.cohort_id, role.label_hex
FROM aircx_current_proof p
JOIN aircx_roles role ON role.cohort_id = p.cohort_id
WHERE p.proof_state = 'unknown'
UNION ALL
SELECT v.row_ordinal, v.cohort_id, role.label_hex
FROM aircx_required_values v
JOIN aircx_roles role ON role.cohort_id = v.cohort_id
WHERE v.reason IS NOT NULL;
