-- Original OBA SQL, MIT. State applicability never partitions measurement history.
CREATE TEMP VIEW stage_measurements AS
SELECT c.equipment_id, c.row_index, c.t, c.next_t, c.segment, c.proof, c.max_gap_seconds,
       p.role, p.window_seconds, o.value
FROM stage_context c CROSS JOIN stage_windows p
LEFT JOIN stage_observations o ON o.row_index = c.row_index AND o.role = p.role;

CREATE TEMP VIEW stage_overlaps AS
SELECT a.equipment_id, a.row_index, a.role, a.window_seconds, a.value AS current_value, a.proof,
       b.value, CASE WHEN b.row_index IS NULL THEN 0
          ELSE LEAST(b.next_t, a.t) - GREATEST(b.t, a.t - a.window_seconds) END AS overlap_seconds
FROM stage_measurements a LEFT JOIN stage_measurements b
  ON b.equipment_id = a.equipment_id AND b.segment = a.segment AND b.role = a.role
 AND b.proof IS TRUE AND b.next_t - b.t <= b.max_gap_seconds
 AND b.t < a.t AND b.next_t > a.t - a.window_seconds;

CREATE TEMP VIEW stage_scales_unchecked AS
SELECT equipment_id, row_index, role, window_seconds, current_value, proof,
       SUM(CASE WHEN value IS NOT NULL THEN overlap_seconds ELSE 0 END) AS valid_seconds,
       MAX(ABS(value)) AS scale
FROM stage_overlaps
GROUP BY equipment_id, row_index, role, window_seconds, current_value, proof;

-- The algebraic threshold exceeds every finite value for W<=0.5; do not divide there.
CREATE TEMP VIEW stage_scales AS
SELECT *, CASE WHEN window_seconds <= 0.5 THEN TRUE
               ELSE scale <= (CAST(1.7976931348623157e308 AS DOUBLE PRECISION) / 2)
                             / window_seconds END AS integral_safe
FROM stage_scales_unchecked;

-- Guard inside each aggregate: PostgreSQL evaluates aggregates before an outer CASE.
CREATE TEMP VIEW stage_integrals AS
SELECT s.*,
       SUM(CASE WHEN s.integral_safe
                THEN b.value * b.overlap_seconds ELSE 0 END) AS integral,
       SUM(CASE WHEN NOT s.integral_safe
                THEN (b.value / NULLIF(s.scale, 0)) * (b.overlap_seconds / NULLIF(s.window_seconds, 0))
                ELSE 0 END) AS normalized
FROM stage_scales s JOIN stage_overlaps b
  ON b.equipment_id = s.equipment_id AND b.row_index = s.row_index AND b.role = s.role
GROUP BY s.equipment_id, s.row_index, s.role, s.window_seconds, s.current_value, s.proof,
         s.valid_seconds, s.scale, s.integral_safe;

CREATE TEMP VIEW stage_means AS
SELECT equipment_id, row_index, role,
       CASE WHEN proof IS NOT TRUE THEN CAST(NULL AS DOUBLE PRECISION)
            WHEN window_seconds = 0 THEN current_value
            WHEN valid_seconds < window_seconds THEN CAST(NULL AS DOUBLE PRECISION)
            WHEN scale = 0 THEN 0
            WHEN integral_safe
              THEN integral / window_seconds
            ELSE scale * LEAST(1.0, GREATEST(-1.0, normalized)) END AS mean
FROM stage_integrals;

CREATE TEMP VIEW stage_measurement_evaluation AS
SELECT c.*,
       c.proof IS TRUE AND c.supported IS TRUE
       AND NOT EXISTS (
           SELECT 1 FROM stage_required_roles r LEFT JOIN stage_observations o
             ON o.row_index = c.row_index AND o.role = r.role WHERE o.value IS NULL)
       AND NOT EXISTS (
           SELECT 1 FROM stage_means m WHERE m.equipment_id = c.equipment_id
             AND m.row_index = c.row_index AND m.mean IS NULL) AS measurement_ready
FROM stage_context c;
