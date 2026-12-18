CREATE TEMP TABLE aircx_daily_results AS
SELECT q.*,r.attempted_range,
       CASE WHEN q.target_count=0
                 THEN CASE WHEN q.reason='no_eligible_data' THEN 'no_eligible_data'
                           ELSE 'target_unavailable' END
            ELSE r.range_reason END AS metric_reason,
       t.truth,
       CASE WHEN q.reason IS NOT NULL OR t.truth IS NULL THEN 'not_assessed'
            WHEN t.truth THEN 'fault' ELSE 'pass' END AS status,
       CASE WHEN q.reason IS NOT NULL THEN q.reason
            WHEN t.truth IS NULL THEN
                 CASE WHEN q.target_count>0 THEN 'arithmetic_unavailable'
                      ELSE 'target_unavailable' END
            ELSE CAST(NULL AS TEXT) END AS verdict_reason
FROM aircx_daily_quality q
JOIN aircx_daily_target_range r ON r.day_ordinal=q.day_ordinal
JOIN aircx_daily_truth t ON t.record_id=q.day_ordinal;
