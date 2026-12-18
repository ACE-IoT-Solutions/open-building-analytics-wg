CREATE TEMP TABLE aircx_sensor_verdicts AS
SELECT r.*, CASE WHEN r.test_id = 'fullyOpen' THEN a.truth
                ELSE (a.truth AND b.truth) OR (c.truth AND d.truth) END AS truth,
       EXISTS(SELECT 1 FROM aircx_sensor_metrics m WHERE m.record_id = r.record_id
                     AND m.reason = 'arithmetic_unavailable') AS arithmetic_failed
FROM aircx_sensor_records r
LEFT JOIN aircx_sensor_components a ON a.record_id = r.record_id AND a.phase = 1
LEFT JOIN aircx_sensor_components b ON b.record_id = r.record_id AND b.phase = 2
LEFT JOIN aircx_sensor_components c ON c.record_id = r.record_id AND c.phase = 3
LEFT JOIN aircx_sensor_components d ON d.record_id = r.record_id AND d.phase = 4;

CREATE TEMP TABLE aircx_sensor_results AS
SELECT *, CASE WHEN reason IS NOT NULL OR truth IS NULL THEN 'not_assessed'
               WHEN truth THEN 'fault' ELSE 'pass' END AS status,
          CASE WHEN reason IS NOT NULL THEN reason
               WHEN truth IS NULL THEN 'arithmetic_unavailable'
               ELSE CAST(NULL AS TEXT) END AS verdict_reason
FROM aircx_sensor_verdicts;

CREATE TEMP TABLE aircx_sensor_rows AS
SELECT p.row_ordinal, o.tick,
       o.gap OR p.parent_state <> 'eligible' OR p.proof_state <> 'on' AS clear_all,
       p.parent_state = 'eligible' AND p.proof_state = 'on'
         AND p.outdoor_damper_command > threshold.wire_value AS open_needed
FROM aircx_current_parent p
JOIN aircx_operating_current o ON o.row_ordinal = p.row_ordinal
LEFT JOIN aircx_parameter_wire threshold ON threshold.name = 'fullyOpenDamperThreshold';
