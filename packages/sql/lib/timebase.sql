-- Original OBA SQL, MIT. Input errors are rejected before evaluation.
-- Control events split eligible held intervals; no events are invented across a data gap.
CREATE TEMP VIEW original_timebase AS
SELECT *, EXTRACT(EPOCH FROM timestamp_utc) AS original_t,
       LEAD(EXTRACT(EPOCH FROM timestamp_utc)) OVER w AS original_next_t
FROM rule_history
WINDOW w AS (PARTITION BY equipment_id ORDER BY timestamp_utc);

CREATE TEMP VIEW event_times AS
SELECT equipment_id, original_t AS event_t FROM original_timebase
UNION
SELECT equipment_id, "testModeStartedAt" AS event_t
FROM original_timebase CROSS JOIN params
WHERE uses_mode_delay AND "testModeStartedAt" >= 0
  AND original_next_t - original_t <= "maxGapSeconds"
  AND "testModeStartedAt" > original_t AND "testModeStartedAt" < original_next_t
UNION
SELECT equipment_id, "testModeStartedAt" + "testModeDurationSeconds" AS event_t
FROM original_timebase CROSS JOIN params
WHERE uses_mode_delay AND "testModeStartedAt" >= 0
  AND original_next_t - original_t <= "maxGapSeconds"
  AND "testModeStartedAt" + "testModeDurationSeconds" > original_t
  AND "testModeStartedAt" + "testModeDurationSeconds" < original_next_t
UNION
SELECT equipment_id, zone_group_mode_last_changed_at + "modeDelaySeconds" AS event_t
FROM original_timebase CROSS JOIN params
WHERE uses_mode_delay AND zone_group_mode_last_changed_at <= original_t
  AND original_next_t - original_t <= "maxGapSeconds"
  AND zone_group_mode_last_changed_at + "modeDelaySeconds" > original_t
  AND zone_group_mode_last_changed_at + "modeDelaySeconds" < original_next_t;

CREATE TEMP VIEW expanded_history AS
SELECT h.*, e.event_t AS t, e.event_t = h.original_t AS is_original
FROM original_timebase h JOIN event_times e
  ON e.equipment_id = h.equipment_id AND e.event_t >= h.original_t
 AND (e.event_t < h.original_next_t OR h.original_next_t IS NULL);

CREATE TEMP VIEW timebase AS
SELECT *, LEAD(t) OVER w AS next_t, LAG(t) OVER w AS previous_t,
       ROW_NUMBER() OVER w AS sample_index
FROM expanded_history
WINDOW w AS (PARTITION BY equipment_id ORDER BY t);
