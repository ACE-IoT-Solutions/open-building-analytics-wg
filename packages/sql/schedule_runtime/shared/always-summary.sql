CREATE TEMP VIEW sr_summary AS
WITH amounts AS (
    SELECT CAST(SUM(CASE WHEN confirmed THEN counted_us ELSE 0 END) AS BIGINT) AS fault_us,
           CAST(SUM(counted_us) AS BIGINT) AS covered_us FROM sr_series
)
SELECT CASE WHEN w.assessment = 'assessed' THEN sr_hours(a.fault_us) ELSE NULL END AS fault_hours,
       sr_hours(a.covered_us) AS covered_hours,
       CASE WHEN w.assessment = 'assessed' THEN sr_percent(a.fault_us, a.covered_us) ELSE NULL END AS fault_pct,
       sr_hours(w.window_us) AS window_hours, sr_hours(w.on_us) AS proven_on_hours,
       sr_hours(w.off_us) AS proven_off_hours,
       sr_hours(greatest(w.window_us - w.on_us - w.off_us, 0)) AS unknown_hours,
       w.assessment
FROM amounts a CROSS JOIN sr_247 w;
