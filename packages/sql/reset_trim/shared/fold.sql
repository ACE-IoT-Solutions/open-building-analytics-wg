-- ABI: rt_raw(partition_id INTEGER, row_id BIGINT, tick BIGINT,
--             raw_fault INTEGER, proof_active INTEGER), rt_parameters(confirm_text TEXT).
-- tick is an exact microsecond ordinal. Host admission rejects duplicate (partition,tick).
-- Original row_id is restored only at output; all windows explicitly order by tick.
CREATE TEMP TABLE rt_intervals AS
WITH stepped AS (
    SELECT *, lead(tick) OVER (PARTITION BY partition_id ORDER BY tick) - tick AS delta_us
    FROM rt_raw
)
SELECT *, CASE WHEN delta_us > 0 AND delta_us <= 3600000000 THEN delta_us ELSE 0 END AS held_us,
       CASE WHEN delta_us > 3600000000 THEN 1 ELSE 0 END AS gap_after
FROM stepped;
CREATE TEMP TABLE rt_streaks AS
WITH predecessor AS (
    SELECT *, lag(raw_fault) OVER (PARTITION BY partition_id ORDER BY tick) AS previous_raw,
           lag(gap_after) OVER (PARTITION BY partition_id ORDER BY tick) AS previous_gap
    FROM rt_intervals
), boundaries AS (
    SELECT *, CASE WHEN raw_fault = previous_raw AND coalesce(previous_gap, 0) = 0
                   THEN 0 ELSE 1 END AS new_streak
    FROM predecessor
)
SELECT *, sum(new_streak) OVER (
    PARTITION BY partition_id ORDER BY tick ROWS UNBOUNDED PRECEDING
) AS streak_id
FROM boundaries;
CREATE TEMP TABLE rt_confirmed AS
WITH accumulated AS (
    SELECT *, sum(held_us) OVER (
        PARTITION BY partition_id, streak_id ORDER BY tick ROWS UNBOUNDED PRECEDING
    ) AS streak_us
    FROM rt_streaks
)
SELECT *, CASE WHEN raw_fault = 1 AND sn_elapsed_ge(streak_us, p.confirm_text)
               THEN 1 ELSE 0 END AS confirmed
FROM accumulated CROSS JOIN rt_parameters p;
