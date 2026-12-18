-- The source pressure-reset comparison is strict, on actual completed-date data.
SELECT record_id,
       CASE WHEN first_available THEN target_range < duct_pressure_reset_allowance
            ELSE CAST(NULL AS BOOLEAN) END AS truth
FROM aircx_rule_metrics;
