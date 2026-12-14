-- Original OBA SQL, MIT. Independent measurement/state-stage context (spec0.2).
-- Config and observations are typed transport relations; no classifier is inferred here.
CREATE TEMP VIEW stage_observed AS
SELECT r.*, c.*,
       CASE WHEN c.fan_source = 'command' AND (f.value < 0 OR f.value > 100)
            THEN CAST(NULL AS BOOLEAN) ELSE f.value > c.fan_threshold END AS proof,
       CASE WHEN NOT c.has_gate THEN TRUE
            WHEN s.value IS NULL OR s.value NOT IN (1,2,3,4,5) THEN CAST(NULL AS BOOLEAN)
            ELSE EXISTS (SELECT 1 FROM stage_allowed_states a WHERE a.state = s.value) END AS supported,
       LEAD(r.t) OVER w AS next_t, LAG(r.t) OVER w AS previous_t
FROM stage_rows r CROSS JOIN stage_config c
LEFT JOIN stage_observations f ON f.row_index = r.row_index AND f.role = c.fan_column
LEFT JOIN stage_observations s ON s.row_index = r.row_index AND s.role = c.state_column
WINDOW w AS (PARTITION BY equipment_id ORDER BY t);

CREATE TEMP VIEW stage_resets AS
SELECT *, CASE WHEN proof IS NOT TRUE OR LAG(proof) OVER w IS NOT TRUE
                    OR t - previous_t > max_gap_seconds THEN 1 ELSE 0 END AS reset,
       CASE WHEN next_t - t <= max_gap_seconds THEN next_t - t ELSE 0 END AS seconds
FROM stage_observed
WINDOW w AS (PARTITION BY equipment_id ORDER BY t);

CREATE TEMP VIEW stage_segments AS
SELECT *, SUM(reset) OVER (PARTITION BY equipment_id ORDER BY t) AS segment
FROM stage_resets;

CREATE TEMP VIEW stage_context AS
SELECT *, MIN(CASE WHEN proof IS TRUE THEN t END)
          OVER (PARTITION BY equipment_id, segment) AS activation_started_at
FROM stage_segments;
