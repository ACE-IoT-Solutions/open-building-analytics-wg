-- Companion availability is independent of the primary verdict. A missing
-- target short-circuits before any difference/target mean is attempted.
CREATE TEMP TABLE aircx_tracking_records AS
SELECT r.record_id,s.*,
       CASE WHEN r.reason IS NOT NULL THEN 'not_evaluated' ELSE 'not_assessed' END AS initial_state,
       CASE WHEN r.reason IS NOT NULL THEN r.reason
            WHEN NOT s.target_bound THEN 'target_unavailable'
            WHEN EXISTS (
                SELECT 1 FROM aircx_window_members m
                LEFT JOIN aircx_target_values t ON t.row_ordinal=m.row_ordinal
                WHERE m.record_id=r.record_id AND t.mean_value IS NULL
            ) THEN 'missing_evidence' ELSE CAST(NULL AS TEXT) END AS initial_reason
FROM aircx_window_records r CROSS JOIN aircx_companion_settings s;
CREATE TEMP TABLE aircx_tracking_metrics (
    record_id BIGINT,metric_name TEXT,value DOUBLE PRECISION,reason TEXT
);
