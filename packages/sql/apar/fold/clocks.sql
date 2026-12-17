-- Independent clock groups; mode changes do not restart occupied or known-hour time.
CREATE TEMP TABLE apar_resets AS
SELECT *,
       CASE WHEN gap_before OR occupied IS NULL OR occupied <> 1
            THEN 1 ELSE 0 END AS occupied_reset,
       CASE WHEN gap_before OR occupied IS NULL OR occupied <> 1 OR mode IS NULL
                      OR previous_occupied IS NULL OR previous_occupied <> 1
                      OR previous_mode IS NULL OR previous_mode <> mode
            THEN 1 ELSE 0 END AS mode_reset,
       CASE WHEN gap_before OR occupied IS NULL OR occupied <> 1 OR mode IS NULL
            THEN 1 ELSE 0 END AS known_reset,
       CASE WHEN NOT gap_before AND occupied = 1 AND previous_occupied = 1
                      AND mode IS NOT NULL AND previous_mode IS NOT NULL
                      AND mode <> previous_mode
            THEN 1 ELSE 0 END AS actual_change
FROM apar_context;

CREATE TEMP TABLE apar_groups AS
SELECT *,
       SUM(occupied_reset) OVER original_rows AS occupied_group,
       SUM(mode_reset) OVER original_rows AS mode_group,
       SUM(known_reset) OVER original_rows AS known_group
FROM apar_resets
WINDOW original_rows AS (
    ORDER BY source_row ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
);

CREATE TEMP TABLE apar_baselines AS
SELECT *,
       MIN(CASE WHEN occupied = 1 THEN unix_seconds END)
           OVER (PARTITION BY occupied_group ORDER BY source_row
                 ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS occupied_start,
       MIN(CASE WHEN occupied = 1 AND mode IS NOT NULL THEN unix_seconds END)
           OVER (PARTITION BY mode_group ORDER BY source_row
                 ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS mode_start,
       MIN(CASE WHEN occupied = 1 AND mode IS NOT NULL THEN unix_seconds END)
           OVER (PARTITION BY known_group ORDER BY source_row
                 ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS known_start
FROM apar_groups;

CREATE TEMP TABLE apar_clocks AS
SELECT *,
       CASE WHEN occupied = 1
            THEN oba_fcu_primitive.op_sub(unix_seconds, occupied_start)
            END AS occupied_elapsed,
       CASE WHEN occupied = 1 AND mode IS NOT NULL
            THEN oba_fcu_primitive.op_sub(unix_seconds, mode_start) END AS mode_elapsed,
       CASE WHEN occupied = 1 AND mode IS NOT NULL
            THEN oba_fcu_primitive.op_sub(unix_seconds, known_start) END AS known_elapsed
FROM apar_baselines;

CREATE TEMP TABLE apar_transitions AS
SELECT p.source_row,
       COUNT(c.source_row) AS actual_change_count,
       CASE WHEN p.occupied = 1 AND p.mode IS NOT NULL AND p.known_elapsed >= 3600
            THEN COUNT(c.source_row) END AS transition_count
FROM apar_clocks p
LEFT JOIN apar_clocks c ON p.known_group = c.known_group
    AND c.source_row <= p.source_row AND c.actual_change = 1
    AND c.unix_seconds > oba_fcu_primitive.op_sub(p.unix_seconds, 3600::DOUBLE PRECISION)
GROUP BY p.source_row, p.occupied, p.mode, p.known_elapsed;
