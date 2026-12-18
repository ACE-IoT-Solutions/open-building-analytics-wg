CREATE TEMP TABLE aircx_unoccupied_verdicts AS
SELECT u.*,
       CASE WHEN u.truth IS NULL THEN 'not_assessed' WHEN u.truth THEN 'fault' ELSE 'pass' END AS status,
       p.mean_value AS pressure,p.reason AS pressure_reason,
       CASE WHEN u.reason IS NOT NULL OR u.truth IS TRUE THEN 'not_evaluated'
            WHEN u.final_reason IS NOT NULL OR p.reason IS NOT NULL THEN 'not_assessed'
            WHEN p.mean_value>=threshold.wire_value THEN 'fault' ELSE 'pass' END AS companion_state,
       CASE WHEN u.reason IS NOT NULL THEN u.reason
            WHEN u.final_reason IS NOT NULL THEN u.final_reason
            WHEN u.truth IS TRUE THEN 'short_circuit'
            ELSE p.reason END AS companion_reason
FROM aircx_unoccupied_results u
LEFT JOIN aircx_unoccupied_pressure p ON p.record_id=u.day_ordinal
JOIN aircx_parameter_wire threshold ON threshold.name='unoccupiedPressureThreshold';
