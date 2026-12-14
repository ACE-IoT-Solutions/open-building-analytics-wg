-- Original OBA SQL, MIT. Measurement history continues while timers suppress evaluation.
CREATE TEMP VIEW stage_control_observations AS
SELECT e.*, c.enabled, c.holdoff_seconds,
       CASE WHEN NOT c.enabled OR c.mode_column IS NULL THEN FALSE
            WHEN m.value IS NULL THEN CAST(NULL AS BOOLEAN)
            ELSE e.t - m.value < c.mode_delay_seconds END AS mode_suppressed,
       c.enabled AND c.test_started_at >= 0 AND e.t >= c.test_started_at
           AND e.t < c.test_started_at + c.test_duration_seconds AS test_mode_active
FROM stage_measurement_evaluation e CROSS JOIN stage_control_config c
LEFT JOIN stage_observations m ON m.row_index = e.row_index AND m.role = c.mode_column;

CREATE TEMP VIEW stage_evaluation AS
SELECT *, measurement_ready AND t - activation_started_at >= holdoff_seconds
          AND (test_mode_active OR mode_suppressed IS FALSE) AS predicate_ready,
       CASE WHEN test_mode_active THEN 0 ELSE confirmation_seconds END AS effective_confirmation_seconds
FROM stage_control_observations;
