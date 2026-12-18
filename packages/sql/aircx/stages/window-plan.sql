-- Selected ordinary windows only; all means use their actual accepted members.
CREATE TEMP TABLE aircx_window_records AS
SELECT emitted_row AS record_id, e.*, c.selected_collector AS collector_id
FROM aircx_selected_events e CROSS JOIN aircx_condition c;
CREATE TEMP TABLE aircx_window_members AS
SELECT r.record_id, m.row_ordinal
FROM aircx_window_records r
JOIN aircx_selected_members m ON m.first_row = r.first_row
WHERE m.row_ordinal <= r.last_row;

-- Lazy scope is declared per source calculation, not inferred from vector facts.
-- component_order=0 denotes an intermediate metric without a Boolean test.
CREATE TEMP TABLE aircx_window_metric_plan AS
SELECT 'aircx.air.low-sat' AS condition_id, 1 AS phase,
       'reheatFractionPercent' AS metric_name, 'fraction' AS metric_kind,
       'zoneReheat' AS role_name, 'reheatOnThreshold' AS operand_name,
       'always' AS scope_kind, CAST(NULL AS TEXT) AS source_metric,
       1 AS component_order, 'reheatFractionAbove' AS component_name,
       'gt' AS comparison, 'reheatFractionThreshold' AS threshold_name
UNION ALL SELECT 'aircx.air.low-sat',2,'meanReheatCommand','temporal','zoneReheat',NULL,
       'first_not_false',NULL,2,'meanReheatAbove','gt','meanReheatThreshold'
UNION ALL SELECT 'aircx.air.high-sat',1,'highDamperFractionPercent','fraction','zoneDampers',
       'highDamperThreshold','always',NULL,1,'highDamperFractionAbove','gt','highDamperFractionThreshold'
UNION ALL SELECT 'aircx.air.high-sat',2,'reheatFractionPercent','fraction','zoneReheat',
       'reheatOnThreshold','first_not_false',NULL,2,'reheatFractionBelow','lt','reheatFractionThreshold'
UNION ALL SELECT 'aircx.air.low-duct-pressure',1,'upperHalfMeanDamper','upper','zoneDampers',NULL,
       'always',NULL,1,'upperHalfAbove','gt','pressureUpperDamperThreshold'
UNION ALL SELECT 'aircx.air.low-duct-pressure',2,'lowerHalfMeanDamper','lower','zoneDampers',NULL,
       'first_not_false',NULL,2,'lowerHalfAbove','gt','pressureLowerDamperThreshold'
UNION ALL SELECT 'aircx.air.high-duct-pressure',1,'upperHalfMeanDamper','upper','zoneDampers',NULL,
       'always',NULL,1,'upperHalfAtMost','le','highPressureDamperThreshold'
UNION ALL SELECT 'aircx.hw.high-loop-pressure',1,'meanPumpCommand','temporal','pumpCommands',NULL,
       'always',NULL,1,'pumpAbove','gt','highPressurePumpThreshold'
UNION ALL SELECT 'aircx.hw.high-loop-pressure',2,'meanOutdoorTemperature','temporal',
       'outdoorTemperature',NULL,'first_not_false',NULL,2,'outdoorAbove','gt','highPressureOutdoorThreshold'
UNION ALL SELECT 'aircx.hw.high-supply-water-temperature',1,'meanPumpCommand','temporal',
       'pumpCommands',NULL,'always',NULL,1,'pumpBelow','lt','highSupplyPumpThreshold'
UNION ALL SELECT 'aircx.hw.high-supply-water-temperature',2,'meanSupplyWaterTemperature','temporal',
       'supplyWaterTemperature',NULL,'first_not_false',NULL,2,'supplyAbove','gt','highSupplyWaterThreshold'
UNION ALL SELECT 'aircx.hw.low-water-delta-t',1,'meanPairedWaterDelta','paired',NULL,NULL,
       'always',NULL,0,NULL,NULL,NULL
UNION ALL SELECT 'aircx.hw.low-water-delta-t',2,'deltaDeficit','parameter_minus',NULL,
       'desiredWaterDifference','intermediate','meanPairedWaterDelta',1,'deltaDeficitAbove',
       'gt','waterDifferenceDeficitAllowance'
UNION ALL SELECT 'aircx.econ.unnecessary-economizing',1,'meanDamper','temporal',
       'outdoorDamperCommand',NULL,'always',NULL,1,'damperAbove','gt','excessDamperThreshold'
UNION ALL SELECT 'aircx.econ.insufficient-economizing',1,'meanDamper','temporal',
       'outdoorDamperCommand',NULL,'always',NULL,1,'damperBelow','lt','economizingDamperThreshold'
UNION ALL SELECT 'aircx.econ.insufficient-economizing',2,'meanThermalOutdoorFraction','thermal',
       NULL,NULL,'first_not_true',NULL,3,'fractionBelow','lt','economizingFractionThreshold'
UNION ALL SELECT 'aircx.econ.excess-outdoor-intake',1,'meanThermalOutdoorFraction','thermal',
       NULL,NULL,'always',NULL,1,'reliableFraction','reliable',NULL
UNION ALL SELECT 'aircx.econ.excess-outdoor-intake',2,'meanDamper','temporal',
       'outdoorDamperCommand',NULL,'reliable_true',NULL,2,'damperExcess','gt','excessDamperThreshold'
UNION ALL SELECT 'aircx.econ.excess-outdoor-intake',3,'fractionExcess','minus_parameter',
       NULL,'desiredOutdoorFraction','reliable_true','meanThermalOutdoorFraction',
       3,'fractionExcess','gt','excessOutdoorFractionAllowance'
UNION ALL SELECT 'aircx.econ.insufficient-outdoor-intake',1,'meanThermalOutdoorFraction','thermal',
       NULL,NULL,'always',NULL,1,'reliableFraction','reliable',NULL
UNION ALL SELECT 'aircx.econ.insufficient-outdoor-intake',2,'fractionShortfall','parameter_minus',
       NULL,'desiredOutdoorFraction','reliable_true','meanThermalOutdoorFraction',
       2,'fractionShortfall','gt','insufficientOutdoorFractionAllowance';

CREATE TEMP TABLE aircx_window_metrics (
    record_id BIGINT, metric_name TEXT, value DOUBLE PRECISION, reason TEXT
);
CREATE TEMP TABLE aircx_window_components (
    record_id BIGINT, component_order BIGINT, component_name TEXT, truth BOOLEAN
);
