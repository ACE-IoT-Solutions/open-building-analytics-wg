-- °F difference after the actual observed-day target range, with strict cutoff.
SELECT record_id,
       CASE WHEN first_available THEN target_range < supply_water_reset_allowance
            ELSE CAST(NULL AS BOOLEAN) END AS truth
FROM aircx_rule_metrics;
