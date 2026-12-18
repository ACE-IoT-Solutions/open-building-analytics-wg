CREATE TEMP TABLE source_totals AS
SELECT 0 AS partition_id,
       sum(CASE WHEN h.confirmed THEN h.held_us ELSE 0 END) AS fault_us,
       sum(h.held_us) AS covered_us,
       sum(CASE WHEN h.proof_active = 1 THEN h.held_us ELSE 0 END) AS active_us,
       s.skipped
FROM ec_confirmed h CROSS JOIN ec_suppression s
GROUP BY s.skipped;
-- No source grouping for empty input; fixed common summary still contains one row.
CREATE TEMP TABLE ec_common AS
WITH original_count AS (SELECT count(*) AS n FROM ec_confirmed),
     suppressed AS (
         SELECT CASE WHEN skipped THEN 0 ELSE fault_us END AS fault_us,
                CASE WHEN skipped THEN 0 ELSE covered_us END AS covered_us,
                CASE WHEN skipped THEN 0 ELSE active_us END AS active_us, skipped
         FROM source_totals
     )
SELECT CASE WHEN c.n = 0 OR t.skipped OR t.active_us <= 0 THEN 'not_assessed'
            WHEN t.fault_us > 0 THEN 'fault' ELSE 'pass' END AS status,
       CASE WHEN c.n = 0 THEN 'no_data'
            WHEN t.skipped THEN 'source_no_run_proof'
            WHEN t.active_us <= 0 THEN 'no_active_time' ELSE NULL END AS reason,
       sn_seconds(coalesce(t.fault_us, 0)) AS fault_seconds,
       sn_seconds(coalesce(t.covered_us, 0)) AS covered_seconds,
       sn_seconds(coalesce(t.active_us, 0)) AS active_seconds
FROM original_count c LEFT JOIN suppressed t ON TRUE;
