-- Strict reliability gates the checked desired-minus-fraction shortfall.
SELECT record_id, CASE WHEN first_truth IS TRUE THEN second_truth ELSE CAST(NULL AS BOOLEAN) END AS truth
FROM aircx_window_component_values;
