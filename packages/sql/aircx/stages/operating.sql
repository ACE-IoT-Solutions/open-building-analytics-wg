CREATE TEMP TABLE aircx_operating_links AS
SELECT c.row_ordinal, c.tick,
       c.tick - LAG(c.tick) OVER (ORDER BY c.row_ordinal) AS link_micros,
       p.parent_state = 'eligible' AND p.proof_state = 'on' AS running,
       p.parent_state, p.parent_reason, p.proof_state, p.group_id
FROM aircx_clock_results c
JOIN aircx_current_parent p ON p.row_ordinal = c.row_ordinal;

CREATE TEMP TABLE aircx_operating_starts AS
SELECT *, COALESCE(link_micros > 300000000, FALSE) AS gap,
       CASE WHEN running AND (
           LAG(running) OVER (ORDER BY row_ordinal) IS NOT TRUE
           OR link_micros > 300000000
       ) THEN 1 ELSE 0 END AS starts_run
FROM aircx_operating_links;

CREATE TEMP TABLE aircx_operating_islands AS
SELECT *, CAST(SUM(starts_run) OVER (
    ORDER BY row_ordinal ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
) AS BIGINT) AS run_id
FROM aircx_operating_starts;

CREATE TEMP TABLE aircx_operating_current AS
SELECT *, CASE WHEN running THEN MIN(CASE WHEN running THEN tick END)
                   OVER (PARTITION BY run_id) ELSE CAST(NULL AS BIGINT) END AS running_since
FROM aircx_operating_islands;
