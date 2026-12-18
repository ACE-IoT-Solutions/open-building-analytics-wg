CREATE TEMP VIEW sr_summary AS
SELECT sr_hours(CAST(SUM(CASE WHEN confirmed THEN counted_us ELSE 0 END) AS BIGINT)) AS fault_hours,
       sr_hours(CAST(SUM(counted_us) AS BIGINT)) AS covered_hours,
       sr_percent(CAST(SUM(CASE WHEN confirmed THEN counted_us ELSE 0 END) AS BIGINT),
                  CAST(SUM(counted_us) AS BIGINT)) AS fault_pct
FROM sr_series;
