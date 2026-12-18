-- Direct one-to-one role joins preserve scalar bits, including signed zero.
-- No MAX/AVG pivot is applied to a scientific DOUBLE merely to select its column.
CREATE TEMP TABLE aircx_required_values AS
SELECT v.*, r.role_name
FROM aircx_cohort_results v
JOIN aircx_roles r ON r.cohort_id = v.cohort_id AND r.full_parent;

CREATE TEMP TABLE aircx_parent_issues AS
SELECT p.row_ordinal,
       MAX(CASE WHEN v.reason = 'arithmetic_unavailable' THEN 1 ELSE 0 END) = 1 AS arithmetic_failed,
       MAX(CASE WHEN v.reason IS NOT NULL THEN 1 ELSE 0 END) = 1 AS required_unknown
FROM aircx_current_proof p
LEFT JOIN aircx_required_values v ON v.row_ordinal = p.row_ordinal
GROUP BY p.row_ordinal;

CREATE TEMP TABLE aircx_parent_sources AS
SELECT p.row_ordinal, p.proof_state, p.reason AS proof_reason,
       issues.arithmetic_failed, issues.required_unknown,
       sat.mean_value AS supply_temperature, dp.mean_value AS duct_pressure,
       dampers.mean_value AS zone_dampers, reheat.mean_value AS zone_reheat,
       lp.mean_value AS loop_pressure, sw.mean_value AS supply_water_temperature,
       rw.mean_value AS return_water_temperature, pumps.mean_value AS pump_commands,
       oat.mean_value AS outdoor_temperature, rat.mean_value AS return_temperature,
       mat.mean_value AS mixed_temperature, cooling.mean_value AS cooling_command,
       oa.mean_value AS outdoor_damper_command
FROM aircx_current_proof p
JOIN aircx_parent_issues issues ON issues.row_ordinal = p.row_ordinal
LEFT JOIN aircx_required_values sat ON sat.row_ordinal = p.row_ordinal
                                   AND sat.role_name = 'supplyTemperature'
LEFT JOIN aircx_required_values dp ON dp.row_ordinal = p.row_ordinal
                                  AND dp.role_name = 'ductPressure'
LEFT JOIN aircx_required_values dampers ON dampers.row_ordinal = p.row_ordinal
                                       AND dampers.role_name = 'zoneDampers'
LEFT JOIN aircx_required_values reheat ON reheat.row_ordinal = p.row_ordinal
                                      AND reheat.role_name = 'zoneReheat'
LEFT JOIN aircx_required_values lp ON lp.row_ordinal = p.row_ordinal AND lp.role_name = 'loopPressure'
LEFT JOIN aircx_required_values sw ON sw.row_ordinal = p.row_ordinal
                                  AND sw.role_name = 'supplyWaterTemperature'
LEFT JOIN aircx_required_values rw ON rw.row_ordinal = p.row_ordinal
                                  AND rw.role_name = 'returnWaterTemperature'
LEFT JOIN aircx_required_values pumps ON pumps.row_ordinal = p.row_ordinal
                                     AND pumps.role_name = 'pumpCommands'
LEFT JOIN aircx_required_values oat ON oat.row_ordinal = p.row_ordinal
                                   AND oat.role_name = 'outdoorTemperature'
LEFT JOIN aircx_required_values rat ON rat.row_ordinal = p.row_ordinal
                                   AND rat.role_name = 'returnTemperature'
LEFT JOIN aircx_required_values mat ON mat.row_ordinal = p.row_ordinal
                                   AND mat.role_name = 'mixedTemperature'
LEFT JOIN aircx_required_values cooling ON cooling.row_ordinal = p.row_ordinal
                                       AND cooling.role_name = 'coolingCommand'
LEFT JOIN aircx_required_values oa ON oa.row_ordinal = p.row_ordinal
                                  AND oa.role_name = 'outdoorDamperCommand';
