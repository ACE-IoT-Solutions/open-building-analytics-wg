CREATE TEMP TABLE aircx_window_attempts AS
SELECT q.record_id,q.metric_name,
       CASE WHEN m.reason IS NOT NULL THEN CAST(NULL AS DOUBLE PRECISION)
            WHEN q.metric_kind IN ('fraction','thermal')
                 THEN oba_fcu_primitive.op_mul(m.mean_value,CAST(100 AS DOUBLE PRECISION))
            ELSE m.mean_value END AS value,
       m.reason
FROM aircx_window_requests q
JOIN aircx_metric_mean_results m ON m.record_id = q.record_id AND m.metric_name = q.metric_name
UNION ALL
SELECT q.record_id,q.metric_name,
       CASE WHEN previous.reason IS NOT NULL THEN CAST(NULL AS DOUBLE PRECISION)
            WHEN q.metric_kind = 'parameter_minus'
                 THEN oba_fcu_primitive.op_sub(p.wire_value,previous.value)
            ELSE oba_fcu_primitive.op_sub(previous.value,p.wire_value) END,
       previous.reason
FROM aircx_window_requests q
JOIN aircx_window_metrics previous ON previous.record_id = q.record_id
                                 AND previous.metric_name = q.source_metric
JOIN aircx_parameter_wire p ON p.name = q.operand_name
WHERE q.metric_kind IN ('parameter_minus','minus_parameter');

INSERT INTO aircx_window_metrics
SELECT record_id,metric_name,
       CASE WHEN reason IS NULL AND oba_fcu_primitive.finite_value(value)
                 THEN value ELSE CAST(NULL AS DOUBLE PRECISION) END,
       CASE WHEN reason IS NOT NULL THEN reason
            WHEN (oba_fcu_primitive.finite_value(value) IS NOT TRUE) THEN 'arithmetic_unavailable'
            ELSE CAST(NULL AS TEXT) END
FROM aircx_window_attempts;

INSERT INTO aircx_window_components
SELECT q.record_id,q.component_order,q.component_name,
       CASE WHEN m.reason IS NOT NULL THEN CAST(NULL AS BOOLEAN)
            WHEN q.comparison = 'gt' THEN m.value > threshold.wire_value
            WHEN q.comparison = 'lt' THEN m.value < threshold.wire_value
            WHEN q.comparison = 'le' THEN m.value <= threshold.wire_value
            WHEN q.comparison = 'reliable' THEN m.value > 0 AND m.value < 125
            ELSE CAST(NULL AS BOOLEAN) END
FROM aircx_window_requests q
JOIN aircx_window_metrics m ON m.record_id = q.record_id AND m.metric_name = q.metric_name
LEFT JOIN aircx_parameter_wire threshold ON threshold.name = q.threshold_name
WHERE q.component_order > 0;

-- The middle insufficiency component reuses the already attempted damper mean.
-- It is tested even when that mean is unavailable, but skipped after damperBelow=true.
INSERT INTO aircx_window_components
SELECT q.record_id,2,'damperAtLeast',
       CASE WHEN m.reason IS NULL THEN m.value >= p.wire_value ELSE CAST(NULL AS BOOLEAN) END
FROM aircx_window_requests q
JOIN aircx_window_metrics m ON m.record_id = q.record_id AND m.metric_name = 'meanDamper'
JOIN aircx_parameter_wire p ON p.name = 'economizingDamperThreshold'
WHERE q.condition_id = 'aircx.econ.insufficient-economizing' AND q.phase = 2;
