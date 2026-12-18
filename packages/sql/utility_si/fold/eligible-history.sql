-- Handwritten native relation stage. Filtering precedes LEAD, exactly as the source.
-- No equipment partition, duplicate collapse, secondary sort key or final hold.
CREATE TEMPORARY VIEW utility_si_bas_intervals AS
SELECT
    timestamp_utc,
    energy_j,
    power_w,
    EXTRACT(EPOCH FROM (
        LEAD(timestamp_utc) OVER (ORDER BY timestamp_utc) - timestamp_utc
    )) AS elapsed_seconds
FROM utility_si_history
WHERE energy_j IS NOT NULL OR power_w IS NOT NULL;
