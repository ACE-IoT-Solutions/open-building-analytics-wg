-- The run fraction uses accepted unoccupied observations, never duration weights.
-- Its separately qualified pressure companion is not OR'ed into this fault verdict.
SELECT record_id,
       CASE WHEN first_available THEN unoccupied_run_percent > unoccupied_run_threshold
            ELSE CAST(NULL AS BOOLEAN) END AS run_fraction_above
FROM aircx_rule_metrics;
