CREATE TEMP TABLE aircx_tracking_ratio AS
SELECT r.record_id,
       CASE WHEN d.reason IS NULL AND t.reason IS NULL AND t.value <> 0
                 THEN oba_fcu_primitive.op_div(d.value,t.value)
            ELSE CAST(NULL AS DOUBLE PRECISION) END AS ratio
FROM aircx_tracking_records r
JOIN aircx_tracking_metrics d ON d.record_id=r.record_id
                            AND d.metric_name='meanAbsoluteTargetDifference'
JOIN aircx_tracking_metrics t ON t.record_id=r.record_id AND t.metric_name='meanTarget'
WHERE r.initial_reason IS NULL;
INSERT INTO aircx_tracking_metrics
SELECT record_id,'trackingPercent',
       CASE WHEN oba_fcu_primitive.finite_value(ratio)
                 AND oba_fcu_primitive.finite_value(
                     oba_fcu_primitive.op_mul(ratio,CAST(100 AS DOUBLE PRECISION)))
                 THEN oba_fcu_primitive.op_mul(ratio,CAST(100 AS DOUBLE PRECISION))
            ELSE CAST(NULL AS DOUBLE PRECISION) END,
       CASE WHEN oba_fcu_primitive.finite_value(ratio)
                 AND oba_fcu_primitive.finite_value(
                     oba_fcu_primitive.op_mul(ratio,CAST(100 AS DOUBLE PRECISION)))
                 THEN CAST(NULL AS TEXT) ELSE 'arithmetic_unavailable' END
FROM aircx_tracking_ratio;
CREATE TEMP TABLE aircx_tracking_results AS
SELECT r.*,CASE WHEN r.initial_reason IS NOT NULL THEN r.initial_state
               WHEN percentage.reason IS NOT NULL OR percentage.value IS NULL THEN 'not_assessed'
               WHEN percentage.value > allowance.wire_value THEN 'fault' ELSE 'pass' END AS state,
       CASE WHEN r.initial_reason IS NOT NULL THEN r.initial_reason
            WHEN percentage.reason IS NOT NULL OR percentage.value IS NULL
                 THEN 'arithmetic_unavailable' ELSE CAST(NULL AS TEXT) END AS reason
FROM aircx_tracking_records r
LEFT JOIN aircx_tracking_metrics percentage ON percentage.record_id=r.record_id
                                          AND percentage.metric_name='trackingPercent'
LEFT JOIN aircx_parameter_wire allowance ON allowance.name='trackingAllowance';
