-- PROPOSED SI POLICY A: explicit checked unit divisions, unqualified/unlinked.
-- Native UTIL-INTERVAL: whole-query exact-timestamp join MAE, not elapsed fault time.
-- The output proxy is NUMERIC scale one. Coverage and percentage remain unknown.
WITH bas_energy AS (
    SELECT
        timestamp_utc,
        COALESCE(
            (CAST(energy_j AS DOUBLE PRECISION) / 3600000.0::DOUBLE PRECISION),
            CASE
                WHEN elapsed_seconds > 0.0
                    AND elapsed_seconds <= (1 * 3600.0)
                THEN (CAST(power_w AS DOUBLE PRECISION) / 1000.0::DOUBLE PRECISION) * elapsed_seconds / 3600.0
                ELSE 0.0
            END
        ) AS interval_kwh
    FROM utility_si_bas_intervals
), utility_energy AS (
    SELECT
        timestamp_utc,
        (CAST(energy_j AS DOUBLE PRECISION) / 3600000.0::DOUBLE PRECISION) AS interval_kwh
    FROM utility_si_interval
    WHERE energy_j IS NOT NULL
), matched_errors AS (
    SELECT ABS(
        COALESCE(bas_energy.interval_kwh, 0.0)
        - COALESCE(utility_energy.interval_kwh, 0.0)
    ) AS absolute_error
    FROM bas_energy
    INNER JOIN utility_energy
        ON bas_energy.timestamp_utc = utility_energy.timestamp_utc
), whole_query AS (
    SELECT AVG(absolute_error) AS mean_absolute_error
    FROM matched_errors
)
SELECT
    '__UTIL_INTERVAL__' AS equipment_id,
    CASE
        WHEN (SELECT COUNT(*) FROM utility_energy) = 0 THEN 0.0
        WHEN mean_absolute_error > CAST(%(threshold)s AS DOUBLE PRECISION) THEN 720.0
        ELSE 0.0
    END AS fault_hours,
    NULL::DOUBLE PRECISION AS covered_hours,
    NULL::DOUBLE PRECISION AS fault_pct
FROM whole_query;
