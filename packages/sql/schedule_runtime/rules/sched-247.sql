--247: source whole-window assessment followed by row proof/streak confirmation.
CREATE TEMP VIEW sr_247 AS
WITH totals AS (
    SELECT CAST(SUM(CASE WHEN r.always_on THEN h.physical_us ELSE 0 END) AS BIGINT) AS on_us,
           CAST(SUM(CASE WHEN NOT r.always_on THEN h.physical_us ELSE 0 END) AS BIGINT) AS off_us,
           MAX(h.epoch_us) - MIN(h.epoch_us) AS window_us
    FROM sr_physical h JOIN sr_row_proof r USING (row_no)
)
SELECT *, CASE WHEN on_us + off_us <= 0 THEN 'no_proof'
               WHEN (on_us + off_us) * 10 < 9 * greatest(window_us, 86400000000)
               THEN 'insufficient_proof' ELSE 'assessed' END AS assessment
FROM totals;
CREATE TEMP VIEW sr_raw AS
SELECT h.row_no, h.epoch_us, h.gap_after, h.physical_us,
       CASE WHEN r.always_on IS NOT NULL THEN h.physical_us ELSE 0 END AS counted_us,
       CASE WHEN r.always_on IS NOT NULL THEN h.physical_us ELSE 0 END AS streak_us,
       COALESCE(w.assessment = 'assessed' AND
                sr_percent_at_least(w.on_us, w.on_us + w.off_us, p.always_literal)
                AND r.always_on, false) AS raw
FROM sr_physical h JOIN sr_row_proof r USING (row_no)
CROSS JOIN sr_247 w CROSS JOIN sr_params p;
-- Install shared/elapsed.sql next, then shared/always-summary.sql.
