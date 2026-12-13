-- Original OBA SQL, MIT. Complete observations accumulate during holdoff.
CREATE TEMP VIEW observed AS
SELECT i.*, p.*,
       supply_fan_operating_status > 0.05 AS proof,
       complete AND supply_fan_operating_status > 0.05 AS valid,
       CASE WHEN next_t - t <= "maxGapSeconds" THEN next_t - t ELSE 0 END AS seconds,
       CASE WHEN uses_mode_delay AND "testModeStartedAt" >= 0
                  AND t >= "testModeStartedAt" AND t < "testModeStartedAt" + "testModeDurationSeconds"
            THEN 0 ELSE "confirmationSeconds" END AS effective_confirmation_seconds,
       CASE WHEN uses_mode_delay
                  AND t - zone_group_mode_last_changed_at < "modeDelaySeconds"
                  AND NOT ("testModeStartedAt" >= 0 AND t >= "testModeStartedAt"
                           AND t < "testModeStartedAt" + "testModeDurationSeconds")
            THEN TRUE ELSE FALSE END AS mode_suppressed
FROM timebase i CROSS JOIN params p;

CREATE TEMP VIEW resets AS
SELECT *,
       CASE WHEN NOT COALESCE(valid, FALSE)
                   OR NOT COALESCE(LAG(valid) OVER w, FALSE)
                   OR t - previous_t > "maxGapSeconds"
            THEN 1 ELSE 0 END AS reset,
       CASE WHEN NOT COALESCE(proof, FALSE)
                   OR NOT COALESCE(LAG(proof) OVER w, FALSE)
                   OR t - previous_t > "maxGapSeconds"
            THEN 1 ELSE 0 END AS gate_reset
FROM observed
WINDOW w AS (PARTITION BY equipment_id ORDER BY t);

CREATE TEMP VIEW segmented AS
SELECT *, SUM(reset) OVER (PARTITION BY equipment_id ORDER BY t) AS segment,
       SUM(gate_reset) OVER (PARTITION BY equipment_id ORDER BY t) AS gate_segment
FROM resets;

CREATE TEMP VIEW windows AS
SELECT *, MIN(t) OVER (PARTITION BY equipment_id, gate_segment) AS started,
       MIN(t) OVER (PARTITION BY equipment_id, segment) AS history_started,
       LAG(signal_value) OVER (PARTITION BY equipment_id, segment ORDER BY t) AS prior_signal
FROM segmented;
