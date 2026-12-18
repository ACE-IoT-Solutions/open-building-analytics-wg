-- Every source rule uses the same all-history forward hold. Last row holds nothing.
CREATE TEMP VIEW sr_physical AS
WITH stepped AS (
    SELECT h.*, LEAD(epoch_us) OVER (ORDER BY row_no) - epoch_us AS delta_us
    FROM sr_history h
)
SELECT *, CASE WHEN delta_us > 0 AND delta_us <= 3600000000 THEN delta_us ELSE 0 END AS physical_us,
       CASE WHEN delta_us > 3600000000 THEN 1 ELSE 0 END AS gap_after
FROM stepped;
