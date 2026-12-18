-- Applicability runs only after CURRENT sensor updates and qualification. The
-- insufficient-outdoor-intake condition deliberately has no method arithmetic.
CREATE TEMP TABLE aircx_economizer_reference AS
SELECT p.row_ordinal, q.qualification, q.reason AS sensor_reason,
       CASE WHEN p.parent_state = 'eligible' AND q.qualification = 'qualified'
                      AND config.condition_id NOT IN (
                          'aircx.econ.insufficient-outdoor-intake',
                          'aircx.econ.temperature-sensor-inconsistency'
                      ) THEN oba_fcu_primitive.op_sub(
                          CASE WHEN config.economizer_method = 'differential-dry-bulb'
                               THEN p.return_temperature ELSE fixed.wire_value END,
                          p.outdoor_temperature
                      ) ELSE CAST(NULL AS DOUBLE PRECISION) END AS temperature_difference
FROM aircx_current_parent p
JOIN aircx_sensor_qualification q ON q.row_ordinal = p.row_ordinal
CROSS JOIN aircx_condition config
LEFT JOIN aircx_parameter_wire fixed ON fixed.name = 'fixedHighLimitTemperature';

CREATE TEMP TABLE aircx_economizer_gate AS
SELECT p.row_ordinal,
       CASE WHEN p.parent_state <> 'eligible'
                 THEN CASE WHEN p.parent_state = 'unknown' THEN 'unknown' ELSE 'excluded' END
            WHEN config.condition_id = 'aircx.econ.temperature-sensor-inconsistency' THEN 'collecting'
            WHEN source.qualification <> 'qualified' THEN 'sensor_blocked'
            WHEN config.condition_id = 'aircx.econ.insufficient-outdoor-intake' THEN 'collecting'
            WHEN (oba_fcu_primitive.finite_value(source.temperature_difference) IS NOT TRUE) THEN 'unknown'
            WHEN config.condition_id = 'aircx.econ.insufficient-economizing'
                 THEN CASE WHEN source.temperature_difference > margin.wire_value
                                AND p.cooling_command > cooling.wire_value
                           THEN 'collecting' ELSE 'leaf_not_applicable' END
            WHEN source.temperature_difference > margin.wire_value THEN 'leaf_not_applicable'
            ELSE 'collecting' END AS collection_state,
       CASE WHEN p.parent_state <> 'eligible' THEN p.parent_reason
            WHEN config.condition_id = 'aircx.econ.temperature-sensor-inconsistency'
                 THEN CASE WHEN operating.gap THEN 'data_gap' ELSE CAST(NULL AS TEXT) END
            WHEN source.qualification <> 'qualified'
                 THEN CASE WHEN operating.gap THEN 'data_gap' ELSE source.sensor_reason END
            WHEN config.condition_id = 'aircx.econ.insufficient-outdoor-intake'
                 THEN CASE WHEN operating.gap THEN 'data_gap' ELSE CAST(NULL AS TEXT) END
            WHEN (oba_fcu_primitive.finite_value(source.temperature_difference) IS NOT TRUE)
                 THEN 'arithmetic_unavailable'
            WHEN (config.condition_id = 'aircx.econ.insufficient-economizing'
                       AND NOT (source.temperature_difference > margin.wire_value
                                AND p.cooling_command > cooling.wire_value))
                      OR (config.condition_id <> 'aircx.econ.insufficient-economizing'
                          AND source.temperature_difference > margin.wire_value)
                 THEN CASE WHEN operating.gap THEN 'data_gap' ELSE 'leaf_not_applicable' END
            WHEN operating.gap THEN 'data_gap'
            ELSE CAST(NULL AS TEXT) END AS collection_reason
FROM aircx_current_parent p
JOIN aircx_economizer_reference source ON source.row_ordinal = p.row_ordinal
JOIN aircx_operating_current operating ON operating.row_ordinal = p.row_ordinal
CROSS JOIN aircx_condition config
LEFT JOIN aircx_parameter_wire margin ON margin.name = 'economizerTemperatureMargin'
LEFT JOIN aircx_parameter_wire cooling ON cooling.name = 'coolingCallThreshold';
