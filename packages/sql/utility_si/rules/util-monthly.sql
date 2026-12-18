-- PROPOSED SI POLICY A: explicit checked unit divisions, unqualified/unlinked.
-- Native UTIL-MONTHLY: each bad utility record contributes the fixed 720 proxy.
-- A power interval belongs wholly to its starting row's UTC month.
WITH bas_months AS (
    SELECT
        TO_CHAR(timestamp_utc AT TIME ZONE 'UTC', 'YYYY-MM') AS billing_period,
        SUM(COALESCE(
            (CAST(energy_j AS DOUBLE PRECISION) / 3600000.0::DOUBLE PRECISION),
            CASE
                WHEN elapsed_seconds > 0.0
                    AND elapsed_seconds <= (1 * 3600.0)
                THEN (CAST(power_w AS DOUBLE PRECISION) / 1000.0::DOUBLE PRECISION) * elapsed_seconds / 3600.0
                ELSE 0.0
            END,
            0.0
        )) AS billed_kwh
    FROM utility_si_bas_intervals
    GROUP BY 1
), utility_bills AS (
    SELECT
        billing_period,
        (CAST(energy_j AS DOUBLE PRECISION) / 3600000.0::DOUBLE PRECISION) AS billed_kwh
    FROM utility_si_monthly
    WHERE energy_j IS NOT NULL
), bill_decisions AS (
    SELECT CASE
        WHEN utility_bills.billed_kwh IS NULL OR utility_bills.billed_kwh <= 0 THEN 0
        WHEN ABS(COALESCE(bas_months.billed_kwh, 0.0) - utility_bills.billed_kwh)
            / utility_bills.billed_kwh * 100.0
            > CAST(%(threshold)s AS DOUBLE PRECISION)
        THEN 1
        ELSE 0
    END AS raw_fault
    FROM utility_bills
    LEFT JOIN bas_months
        ON bas_months.billing_period = utility_bills.billing_period
)
SELECT
    '__UTIL_MONTHLY__' AS equipment_id,
    CAST(SUM(raw_fault) AS DOUBLE PRECISION) * 720.0 AS fault_hours,
    NULL::DOUBLE PRECISION AS covered_hours,
    NULL::DOUBLE PRECISION AS fault_pct
FROM bill_decisions;
