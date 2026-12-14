-- Original OBA SQL, MIT. Normalize original evidence before any held synthetic observation.
CREATE TEMP VIEW stage_original_timebase AS
SELECT *, LEAD(t) OVER (PARTITION BY equipment_id ORDER BY t) AS next_original_t
FROM stage_original_rows CROSS JOIN (SELECT max_gap_seconds FROM stage_config) c;

CREATE TEMP VIEW stage_normalized_observations AS
SELECT o.row_index, o.role,
       CASE WHEN o.role = c.mode_column AND o.value > r.t
            THEN CAST(NULL AS DOUBLE PRECISION) ELSE o.value END AS value
FROM stage_original_observations o JOIN stage_original_rows r ON r.row_index = o.row_index
CROSS JOIN stage_control_config c;

CREATE TEMP VIEW stage_event_times AS
SELECT equipment_id, t FROM stage_original_timebase
UNION
SELECT equipment_id, test_started_at FROM stage_original_timebase CROSS JOIN stage_control_config
WHERE enabled AND test_started_at >= 0 AND next_original_t - t <= max_gap_seconds
  AND test_started_at > t AND test_started_at < next_original_t
UNION
SELECT equipment_id, test_started_at + test_duration_seconds
FROM stage_original_timebase CROSS JOIN stage_control_config
WHERE enabled AND test_started_at >= 0 AND next_original_t - t <= max_gap_seconds
  AND test_started_at + test_duration_seconds > t
  AND test_started_at + test_duration_seconds < next_original_t
UNION
SELECT r.equipment_id, o.value + c.mode_delay_seconds
FROM stage_original_timebase r CROSS JOIN stage_control_config c
JOIN stage_normalized_observations o ON o.row_index = r.row_index AND o.role = c.mode_column
WHERE enabled AND o.value IS NOT NULL AND r.next_original_t - r.t <= max_gap_seconds
  AND o.value + c.mode_delay_seconds > r.t AND o.value + c.mode_delay_seconds < r.next_original_t;

CREATE TEMP VIEW stage_rows AS
SELECT r.equipment_id, ROW_NUMBER() OVER (PARTITION BY r.equipment_id ORDER BY e.t) - 1 AS row_index,
       e.t, r.row_index AS source_index, e.t = r.t AS is_original
FROM stage_original_timebase r JOIN stage_event_times e
  ON e.equipment_id = r.equipment_id AND e.t >= r.t
 AND (e.t < r.next_original_t OR r.next_original_t IS NULL);

CREATE TEMP VIEW stage_observations AS
SELECT r.row_index, o.role, o.value
FROM stage_rows r JOIN stage_normalized_observations o ON o.row_index = r.source_index;
