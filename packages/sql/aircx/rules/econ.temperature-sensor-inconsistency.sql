-- Two required sensor collectors run independently before downstream decisions.
-- The mixing Boolean is (A AND B) OR (C AND D), with source lazy metric scopes.
SELECT record_id,
       CASE WHEN first_available THEN mean_outdoor_minus_mixed > mixing_allowance
            ELSE CAST(NULL AS BOOLEAN) END AS outdoor_minus_mixed_above,
       CASE WHEN first_available AND mean_outdoor_minus_mixed <= mixing_allowance
            THEN CAST(NULL AS BOOLEAN)
            WHEN second_available THEN mean_return_minus_mixed > mixing_allowance
            ELSE CAST(NULL AS BOOLEAN) END AS return_minus_mixed_above,
       CASE WHEN first_available AND mean_outdoor_minus_mixed > mixing_allowance
                      AND second_available AND mean_return_minus_mixed > mixing_allowance
            THEN CAST(NULL AS BOOLEAN)
            WHEN third_available THEN mean_mixed_minus_outdoor > mixing_allowance
            ELSE CAST(NULL AS BOOLEAN) END AS mixed_minus_outdoor_above,
       CASE WHEN (first_available AND mean_outdoor_minus_mixed > mixing_allowance
                       AND second_available AND mean_return_minus_mixed > mixing_allowance)
                  OR (third_available AND mean_mixed_minus_outdoor <= mixing_allowance)
            THEN CAST(NULL AS BOOLEAN)
            WHEN fourth_available THEN mean_mixed_minus_return > mixing_allowance
            ELSE CAST(NULL AS BOOLEAN) END AS mixed_minus_return_above,
       CASE WHEN open_available THEN mean_absolute_outdoor_mixed_difference > open_allowance
            ELSE CAST(NULL AS BOOLEAN) END AS mean_absolute_difference_above
FROM aircx_rule_metrics;
