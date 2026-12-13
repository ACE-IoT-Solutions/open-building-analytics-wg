-- Original OBA SQL, MIT. Native classifier: spec/operating-state.md.
-- Input configuration is explicit; endpoint columns are current controller observations.
CREATE TEMP VIEW classifier_inputs AS
SELECT r.row_index, c.*,
       f.value AS proof, s.value AS supplied_state,
       CASE WHEN c.heating_installed THEN h.value ELSE 0 END AS heat,
       CASE WHEN c.cooling_installed THEN k.value ELSE 0 END AS cool,
       d.value AS damper,
       CASE WHEN c.topology = 'relief_separate_minimum' THEN 0
            WHEN c.endpoint_column IS NULL THEN c.endpoint_constant ELSE e.value END AS lower_endpoint,
       CASE WHEN c.topology = 'return_fan' THEN 0 ELSE 100 END AS upper_endpoint
FROM classifier_rows r CROSS JOIN classifier_config c
LEFT JOIN classifier_observations f ON f.row_index = r.row_index AND f.column_name = c.fan_column
LEFT JOIN classifier_observations s ON s.row_index = r.row_index AND s.column_name = c.state_column
LEFT JOIN classifier_observations h ON h.row_index = r.row_index AND h.column_name = c.heating_column
LEFT JOIN classifier_observations k ON k.row_index = r.row_index AND k.column_name = c.cooling_column
LEFT JOIN classifier_observations d ON d.row_index = r.row_index AND d.column_name = c.damper_column
LEFT JOIN classifier_observations e ON e.row_index = r.row_index AND e.column_name = c.endpoint_column;

CREATE TEMP VIEW classifier_bad_cells AS
SELECT row_index, column_name,
       CASE WHEN value IS NULL THEN 'missing_input' ELSE 'invalid_input' END AS reason,
       ROW_NUMBER() OVER (PARTITION BY row_index ORDER BY column_name COLLATE "C") AS priority
FROM (
    SELECT row_index, heating_column AS column_name, heat AS value
    FROM classifier_inputs WHERE mode = 'derived' AND heating_installed
    UNION ALL
    SELECT row_index, cooling_column, cool
    FROM classifier_inputs WHERE mode = 'derived' AND cooling_installed
    UNION ALL
    SELECT row_index, damper_column, damper FROM classifier_inputs WHERE mode = 'derived'
    UNION ALL
    SELECT row_index, endpoint_column, lower_endpoint FROM classifier_inputs
    WHERE mode = 'derived' AND endpoint_column IS NOT NULL
) cells
WHERE value IS NULL OR value < 0 OR value > 100;

-- Treat states1–4 as a set: coincident endpoints can yield overlapping matches.
CREATE TEMP VIEW classifier_matches AS
SELECT *,
       CASE WHEN heat > 0 AND cool = 0 AND damper = lower_endpoint THEN 1 ELSE 0 END AS state1,
       CASE WHEN heat = 0 AND cool = 0
                  AND damper > LEAST(lower_endpoint, upper_endpoint)
                  AND damper < GREATEST(lower_endpoint, upper_endpoint) THEN 1 ELSE 0 END AS state2,
       CASE WHEN heat = 0 AND cool > 0 AND damper = upper_endpoint THEN 1 ELSE 0 END AS state3,
       CASE WHEN heat = 0 AND cool > 0 AND damper = lower_endpoint THEN 1 ELSE 0 END AS state4
FROM classifier_inputs;

CREATE TEMP VIEW classifier_decisions AS
SELECT m.*, b.column_name AS bad_column, b.reason AS bad_reason,
       CASE WHEN proof IS NULL THEN 'run_proof_unknown'
            WHEN fan_source = 'command' AND (proof < 0 OR proof > 100) THEN 'invalid_input'
            WHEN proof <= fan_threshold THEN 'run_proof_false'
            WHEN mode = 'supplied' AND supplied_state IS NULL THEN 'missing_input'
            WHEN mode = 'supplied' AND supplied_state NOT IN (1,2,3,4,5) THEN 'invalid_state'
            WHEN mode = 'derived' AND b.column_name IS NOT NULL THEN b.reason
            WHEN mode = 'derived' AND state1 + state2 + state3 + state4 > 1 THEN 'ambiguous_state'
            ELSE NULL END AS decision_reason
FROM classifier_matches m LEFT JOIN classifier_bad_cells b
ON b.row_index = m.row_index AND b.priority = 1;

CREATE TEMP VIEW classifier_output AS
SELECT row_index,
       CASE WHEN decision_reason IS NOT NULL THEN CAST(NULL AS INTEGER)
            WHEN mode = 'supplied' THEN CAST(supplied_state AS INTEGER)
            WHEN state1 + state2 + state3 + state4 = 0 THEN 5
            ELSE state1 + 2 * state2 + 3 * state3 + 4 * state4 END AS state,
       CASE WHEN decision_reason IS NULL THEN 'classified'
            WHEN decision_reason = 'run_proof_false' THEN 'equipment_off'
            ELSE 'unknown' END AS assessment,
       decision_reason AS reason,
       CASE WHEN decision_reason = 'run_proof_unknown'
                  OR (fan_source = 'command' AND (proof < 0 OR proof > 100)) THEN fan_column
            WHEN decision_reason IN ('run_proof_false', 'ambiguous_state') THEN NULL
            WHEN mode = 'supplied' AND decision_reason IS NOT NULL THEN state_column
            WHEN decision_reason IS NOT NULL THEN bad_column ELSE NULL END AS input
FROM classifier_decisions;
