-- MOTOR: assessed first-nonnull proof, source occupancy, percent zone satisfaction.
CREATE TEMP VIEW sr_raw AS
WITH assessed AS (
    SELECT h.*, r.motor_on,
           r.motor_on IS NOT NULL AND occupancy_status IS NOT NULL AND
               zone_satisfied_fraction IS NOT NULL AS assessed
    FROM sr_physical h JOIN sr_row_proof r USING (row_no)
)
SELECT h.row_no, h.epoch_us, h.gap_after, h.physical_us,
       CASE WHEN assessed THEN physical_us ELSE 0 END AS counted_us,
       physical_us AS streak_us,
       COALESCE(assessed AND motor_on AND sr_unoccupied(occupancy_status)
                AND zone_satisfied_fraction >= p.zone_limit, false) AS raw
FROM assessed h CROSS JOIN sr_params p;
-- p.zone_limit is materialized once from native sr_motor_threshold, never host arithmetic.
-- Install shared/elapsed.sql next, then shared/schedule-summary.sql.
