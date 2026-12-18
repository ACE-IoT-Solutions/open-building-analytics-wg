CREATE TEMP TABLE aircx_window_requests AS
SELECT r.record_id, p.*
FROM aircx_window_records r
CROSS JOIN aircx_condition c
JOIN aircx_window_metric_plan p ON p.condition_id = c.condition_id AND p.phase = __PHASE__
LEFT JOIN aircx_window_components first_test ON first_test.record_id = r.record_id
                                          AND first_test.component_order = 1
WHERE r.reason IS NULL AND (
    p.scope_kind IN ('always','intermediate')
    OR (p.scope_kind = 'first_not_false' AND first_test.truth IS DISTINCT FROM FALSE)
    OR (p.scope_kind = 'first_not_true' AND first_test.truth IS DISTINCT FROM TRUE)
    OR (p.scope_kind = 'reliable_true' AND first_test.truth IS TRUE)
);

CREATE TEMP TABLE aircx_metric_requests AS
SELECT record_id, metric_name FROM aircx_window_requests
WHERE metric_kind NOT IN ('parameter_minus','minus_parameter');

-- One per-row ordered current mean. The HW OAT role was admitted leaf-locally;
-- it is not promoted into the shared hot-water parent requirements.
CREATE TEMP TABLE aircx_window_term_sources AS
SELECT q.*, m.row_ordinal, v.mean_value AS current_value,
       p.wire_value AS operand_value
FROM aircx_window_requests q
JOIN aircx_window_members m ON m.record_id = q.record_id
LEFT JOIN aircx_required_values v ON v.row_ordinal = m.row_ordinal AND v.role_name = q.role_name
LEFT JOIN aircx_parameter_wire p ON p.name = q.operand_name
WHERE q.metric_kind NOT IN ('parameter_minus','minus_parameter')
  AND q.role_name IS DISTINCT FROM 'outdoorTemperature'
UNION ALL
SELECT q.*, m.row_ordinal,
       CASE WHEN c.group_id = 'hot-water' THEN g.leaf_outdoor_temperature
            ELSE p.outdoor_temperature END, operand.wire_value
FROM aircx_window_requests q
JOIN aircx_window_members m ON m.record_id = q.record_id
CROSS JOIN aircx_condition c
JOIN aircx_current_parent p ON p.row_ordinal = m.row_ordinal
JOIN aircx_regular_gate g ON g.row_ordinal = m.row_ordinal
LEFT JOIN aircx_parameter_wire operand ON operand.name = q.operand_name
WHERE q.role_name = 'outdoorTemperature';

CREATE TEMP TABLE aircx_window_fraction AS
SELECT s.record_id,s.metric_name,s.row_ordinal,
       oba_fcu_primitive.op_div(
           CAST(SUM(CASE WHEN m.converted > s.operand_value THEN 1 ELSE 0 END) AS DOUBLE PRECISION),
           CAST(COUNT(*) AS DOUBLE PRECISION)) AS fraction
FROM aircx_window_term_sources s
JOIN aircx_roles r ON r.role_name = s.role_name
JOIN aircx_required_converted m ON m.row_ordinal = s.row_ordinal AND m.cohort_id = r.cohort_id
WHERE s.metric_kind = 'fraction'
GROUP BY s.record_id,s.metric_name,s.row_ordinal,s.operand_value;

CREATE TEMP TABLE aircx_window_sorted AS
SELECT s.*,
       ROW_NUMBER() OVER (PARTITION BY record_id,metric_name
                         ORDER BY current_value DESC,row_ordinal) AS sorted_ordinal,
       COUNT(*) OVER (PARTITION BY record_id,metric_name) AS sorted_count
FROM aircx_window_term_sources s WHERE metric_kind IN ('upper','lower');

CREATE TEMP TABLE aircx_window_difference AS
SELECT s.*,
       CASE WHEN s.metric_kind = 'paired'
                 THEN oba_fcu_primitive.op_sub(p.supply_water_temperature,p.return_water_temperature)
            WHEN s.metric_kind = 'thermal'
                 THEN oba_fcu_primitive.op_sub(p.mixed_temperature,p.return_temperature)
            ELSE s.current_value END AS numerator,
       CASE WHEN s.metric_kind = 'thermal'
                 THEN oba_fcu_primitive.op_sub(p.outdoor_temperature,p.return_temperature)
            ELSE CAST(NULL AS DOUBLE PRECISION) END AS denominator
FROM aircx_window_term_sources s
JOIN aircx_current_parent p ON p.row_ordinal = s.row_ordinal
WHERE s.metric_kind IN ('paired','thermal','temporal');

CREATE TEMP TABLE aircx_window_term_values AS
SELECT record_id,metric_name,row_ordinal AS ordering,
       CASE WHEN metric_kind = 'thermal' AND oba_fcu_primitive.finite_value(numerator)
                    AND oba_fcu_primitive.finite_value(denominator) AND denominator <> 0
                 THEN oba_fcu_primitive.op_div(numerator,denominator)
            WHEN metric_kind = 'thermal' THEN CAST(NULL AS DOUBLE PRECISION)
            ELSE numerator END AS value
FROM aircx_window_difference
UNION ALL
SELECT record_id,metric_name,row_ordinal,fraction FROM aircx_window_fraction
UNION ALL
SELECT record_id,metric_name,sorted_ordinal,current_value FROM aircx_window_sorted
WHERE (metric_kind = 'upper' AND CAST(sorted_ordinal AS DECIMAL(38,0)) * 2
                                  <= CAST(sorted_count AS DECIMAL(38,0)) + 1)
   OR (metric_kind = 'lower' AND CAST(sorted_ordinal AS DECIMAL(38,0)) * 2
                                  > CAST(sorted_count AS DECIMAL(38,0)) + 1);

CREATE TEMP TABLE aircx_metric_terms AS
SELECT record_id,metric_name,
       CAST(ROW_NUMBER() OVER (PARTITION BY record_id,metric_name ORDER BY ordering) AS BIGINT)
           AS term_ordinal,
       value, CASE WHEN oba_fcu_primitive.finite_value(value) THEN CAST(NULL AS TEXT)
                   ELSE 'arithmetic_unavailable' END AS issue
FROM aircx_window_term_values;
