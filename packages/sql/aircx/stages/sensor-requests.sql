-- __PHASE__ is an internal fixed integer chosen by the source stage driver.
-- SQL three-valued truth controls lazy scope: unknown still attempts the next
-- AND operand; an already-true left disjunction skips both right operands.
CREATE TEMP TABLE aircx_sensor_requests AS
SELECT r.record_id, p.*
FROM aircx_sensor_records r
JOIN aircx_sensor_metric_plan p ON p.test_id = r.test_id AND p.phase = __PHASE__
LEFT JOIN aircx_sensor_components first_test ON first_test.record_id = r.record_id
                                         AND first_test.phase = 1
LEFT JOIN aircx_sensor_components second_test ON second_test.record_id = r.record_id
                                          AND second_test.phase = 2
LEFT JOIN aircx_sensor_components third_test ON third_test.record_id = r.record_id
                                         AND third_test.phase = 3
WHERE r.reason IS NULL AND (
    p.phase = 1
    OR (p.phase = 2 AND first_test.truth IS DISTINCT FROM FALSE)
    OR (p.phase = 3 AND (first_test.truth AND second_test.truth) IS DISTINCT FROM TRUE)
    OR (p.phase = 4 AND (first_test.truth AND second_test.truth) IS DISTINCT FROM TRUE
                   AND third_test.truth IS DISTINCT FROM FALSE)
);

CREATE TEMP TABLE aircx_sensor_term_difference AS
SELECT q.record_id, q.metric_name, q.absolute_value, m.row_ordinal,
       oba_fcu_primitive.op_sub(l.mean_value, r.mean_value) AS difference
FROM aircx_sensor_requests q
JOIN aircx_sensor_members m ON m.record_id = q.record_id
JOIN aircx_required_values l ON l.row_ordinal = m.row_ordinal AND l.role_name = q.left_role
JOIN aircx_required_values r ON r.row_ordinal = m.row_ordinal AND r.role_name = q.right_role;

CREATE TEMP TABLE aircx_metric_requests AS
SELECT record_id, metric_name FROM aircx_sensor_requests;
CREATE TEMP TABLE aircx_metric_terms AS
SELECT record_id, metric_name,
       CAST(ROW_NUMBER() OVER (PARTITION BY record_id, metric_name ORDER BY row_ordinal)
            AS BIGINT) AS term_ordinal,
       CASE WHEN absolute_value THEN ABS(difference) ELSE difference END AS value,
       CASE WHEN oba_fcu_primitive.finite_value(difference) THEN CAST(NULL AS TEXT)
            ELSE 'arithmetic_unavailable' END AS issue
FROM aircx_sensor_term_difference;
