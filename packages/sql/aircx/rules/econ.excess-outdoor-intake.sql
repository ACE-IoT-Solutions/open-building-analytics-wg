-- Strict reliability gates two independently attempted excess flags.
SELECT record_id, CASE WHEN first_truth IS TRUE THEN second_truth OR third_truth ELSE CAST(NULL AS BOOLEAN) END AS truth
FROM aircx_window_component_values;
