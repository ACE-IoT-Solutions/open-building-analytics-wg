CREATE TEMP TABLE aircx_window_results AS
SELECT r.*, CASE WHEN r.reason IS NOT NULL OR t.truth IS NULL THEN 'not_assessed'
                 WHEN t.truth THEN 'fault' ELSE 'pass' END AS status,
       CASE WHEN r.reason IS NOT NULL THEN r.reason
            WHEN first_test.truth IS FALSE AND c.condition_id IN (
                'aircx.econ.excess-outdoor-intake','aircx.econ.insufficient-outdoor-intake'
            ) THEN 'unreliable_fraction'
            WHEN t.truth IS NULL THEN 'arithmetic_unavailable'
            ELSE CAST(NULL AS TEXT) END AS verdict_reason,
       EXISTS(SELECT 1 FROM aircx_window_metrics m WHERE m.record_id=r.record_id
              AND m.reason='arithmetic_unavailable') AS arithmetic_failed
FROM aircx_window_records r
JOIN aircx_rule_truth t ON t.record_id=r.record_id
CROSS JOIN aircx_condition c
LEFT JOIN aircx_window_components first_test ON first_test.record_id=r.record_id
                                          AND first_test.component_order=1;
