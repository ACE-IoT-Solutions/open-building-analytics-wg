-- Comparison/metric availability and calendar quality are separate. A target
-- range may remain available even when an earlier quality flag blocks its test.
CREATE TEMP TABLE aircx_rule_metrics AS
SELECT q.day_ordinal AS record_id,q.reason IS NULL AND r.range_reason IS NULL AS first_available,
       r.attempted_range AS target_range,
       sat.wire_value AS sat_reset_allowance,dp.wire_value AS duct_pressure_reset_allowance,
       lp.wire_value AS loop_pressure_reset_allowance,sw.wire_value AS supply_water_reset_allowance
FROM aircx_daily_quality q
JOIN aircx_daily_target_range r ON r.day_ordinal=q.day_ordinal
LEFT JOIN aircx_parameter_wire sat ON sat.name='satResetAllowance'
LEFT JOIN aircx_parameter_wire dp ON dp.name='ductPressureResetAllowance'
LEFT JOIN aircx_parameter_wire lp ON lp.name='loopPressureResetAllowance'
LEFT JOIN aircx_parameter_wire sw ON sw.name='supplyWaterResetAllowance';
