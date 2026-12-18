-- Completed observed local dates only. Daily target extrema are source-wire °F;
-- subtract once through the checked primitive before this inclusive comparison.
SELECT record_id,
       CASE WHEN first_available THEN target_range <= sat_reset_allowance
            ELSE CAST(NULL AS BOOLEAN) END AS truth
FROM aircx_rule_metrics;
