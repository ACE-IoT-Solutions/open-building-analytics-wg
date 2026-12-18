CREATE TEMP TABLE ec_intervals AS
WITH stepped AS (
    SELECT *, lead(tick) OVER (ORDER BY tick) - tick AS delta_us FROM ec_raw
)
SELECT *, CASE WHEN delta_us > 0 AND delta_us <= 3600000000 THEN delta_us ELSE 0 END AS held_us,
       CASE WHEN delta_us > 3600000000 THEN TRUE ELSE FALSE END AS gap_after
FROM stepped;
CREATE TEMP TABLE ec_streaks AS
WITH previous AS (
    SELECT *, lag(raw_fault) OVER (ORDER BY tick) AS prior_raw,
           lag(gap_after) OVER (ORDER BY tick) AS prior_gap FROM ec_intervals
), boundaries AS (
    SELECT *, CASE WHEN raw_fault = prior_raw AND NOT coalesce(prior_gap, FALSE)
                   THEN 0 ELSE 1 END AS new_streak FROM previous
)
SELECT *, sum(new_streak) OVER (ORDER BY tick ROWS UNBOUNDED PRECEDING) AS streak_id
FROM boundaries;
CREATE TEMP TABLE ec_confirmed AS
WITH accumulated AS (
    SELECT *, sum(held_us) OVER (
        PARTITION BY streak_id ORDER BY tick ROWS UNBOUNDED PRECEDING
    ) AS streak_us FROM ec_streaks
)
SELECT *, CASE WHEN raw_fault AND sn_elapsed_ge(streak_us, p.confirm_text)
               THEN TRUE ELSE FALSE END AS confirmed
FROM accumulated CROSS JOIN ec_parameters p;
