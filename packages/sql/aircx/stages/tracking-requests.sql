CREATE TEMP TABLE aircx_metric_requests AS
SELECT r.record_id,
       CASE WHEN __PHASE__ = 1 THEN 'meanAbsoluteTargetDifference' ELSE 'meanTarget' END AS metric_name
FROM aircx_tracking_records r
LEFT JOIN aircx_tracking_metrics previous ON previous.record_id=r.record_id
                                       AND previous.metric_name='meanAbsoluteTargetDifference'
WHERE r.initial_reason IS NULL AND (__PHASE__ = 1 OR previous.reason IS NULL);
CREATE TEMP TABLE aircx_tracking_difference AS
SELECT q.record_id,q.metric_name,m.row_ordinal,
       CASE WHEN __PHASE__ = 1
                 THEN oba_fcu_primitive.op_sub(t.mean_value,measured.mean_value)
            ELSE t.mean_value END AS value
FROM aircx_metric_requests q
JOIN aircx_window_members m ON m.record_id=q.record_id
JOIN aircx_tracking_records r ON r.record_id=q.record_id
JOIN aircx_target_values t ON t.row_ordinal=m.row_ordinal
JOIN aircx_required_values measured ON measured.row_ordinal=m.row_ordinal
                                   AND measured.role_name=r.measured_role;
CREATE TEMP TABLE aircx_metric_terms AS
SELECT record_id,metric_name,
       CAST(ROW_NUMBER() OVER (PARTITION BY record_id,metric_name ORDER BY row_ordinal) AS BIGINT)
           AS term_ordinal,
       CASE WHEN __PHASE__ = 1 THEN ABS(value) ELSE value END AS value,
       CASE WHEN oba_fcu_primitive.finite_value(value) THEN CAST(NULL AS TEXT)
            ELSE 'arithmetic_unavailable' END AS issue
FROM aircx_tracking_difference;
