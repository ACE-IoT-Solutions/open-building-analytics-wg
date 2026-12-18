-- sr_raw is the selected rule relation. Integer sums preserve original exact NUMERIC holds.
CREATE TEMP VIEW sr_series AS
WITH lagged AS (
    SELECT *, CASE WHEN raw = LAG(raw) OVER (ORDER BY row_no)
                        AND COALESCE(LAG(gap_after) OVER (ORDER BY row_no), 0) = 0
                   THEN 0 ELSE 1 END AS new_streak
    FROM sr_raw
), islands AS (
    SELECT *, SUM(new_streak) OVER (ORDER BY row_no ROWS UNBOUNDED PRECEDING) AS streak
    FROM lagged
), elapsed AS (
    SELECT *, CAST(SUM(streak_us) OVER (
        PARTITION BY streak ORDER BY row_no ROWS UNBOUNDED PRECEDING
    ) AS BIGINT) AS elapsed_us FROM islands
)
SELECT e.*, raw AND sr_elapsed_ge(elapsed_us, p.confirm_literal) AS confirmed
FROM elapsed e CROSS JOIN sr_params p;
