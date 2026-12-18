-- Terms are created ONLY for the selected lazy calculation. term_ordinal is
-- contiguous in the source-prescribed order (chronological, or sorted pressure
-- half order); no aggregate SUM/AVG or algebraic prefix subtraction is used.
CREATE TEMP TABLE aircx_metric_shape AS
SELECT request.record_id, request.metric_name,
       COUNT(term.term_ordinal) AS term_count,
       MAX(CASE WHEN term.issue = 'arithmetic_unavailable' THEN 1 ELSE 0 END) = 1
           AS term_arithmetic_failed,
       MAX(CASE WHEN term.issue IS NOT NULL AND term.issue <> 'arithmetic_unavailable'
                THEN 1 ELSE 0 END) = 1 AS missing_term
FROM aircx_metric_requests request
LEFT JOIN aircx_metric_terms term ON term.record_id = request.record_id
                                 AND term.metric_name = request.metric_name
GROUP BY request.record_id, request.metric_name;

CREATE TEMP TABLE aircx_metric_scan AS
WITH RECURSIVE ordered_scan AS (
    SELECT record_id, metric_name, term_count, term_arithmetic_failed, missing_term,
           CAST(0 AS BIGINT) AS term_ordinal,
           CAST(0 AS DOUBLE PRECISION) AS total, FALSE AS sum_failed
    FROM aircx_metric_shape
    UNION ALL
    SELECT s.record_id, s.metric_name, s.term_count, s.term_arithmetic_failed, s.missing_term,
           t.term_ordinal,
           CASE WHEN s.term_arithmetic_failed OR s.missing_term OR s.sum_failed
                     OR (oba_fcu_primitive.finite_value(t.value) IS NOT TRUE)
                THEN CAST(NULL AS DOUBLE PRECISION)
                ELSE oba_fcu_primitive.op_add(s.total, t.value) END,
           s.sum_failed OR (NOT s.term_arithmetic_failed AND NOT s.missing_term AND
                 ((oba_fcu_primitive.finite_value(t.value) IS NOT TRUE)
                  OR (oba_fcu_primitive.finite_value(
                       oba_fcu_primitive.op_add(s.total, t.value)) IS NOT TRUE)))
    FROM ordered_scan s
    JOIN aircx_metric_terms t ON t.record_id = s.record_id
                            AND t.metric_name = s.metric_name
                            AND t.term_ordinal = s.term_ordinal + 1
)
SELECT * FROM ordered_scan;

CREATE TEMP TABLE aircx_metric_mean_results AS
SELECT record_id, metric_name,
       CASE WHEN term_arithmetic_failed OR missing_term OR sum_failed OR term_count = 0
                 THEN CAST(NULL AS DOUBLE PRECISION)
            ELSE oba_fcu_primitive.op_div(total, CAST(term_count AS DOUBLE PRECISION)) END
            AS mean_value,
       CASE WHEN missing_term THEN 'missing_evidence'
            WHEN term_arithmetic_failed OR sum_failed OR term_count = 0
                 THEN 'arithmetic_unavailable'
            ELSE CAST(NULL AS TEXT) END AS reason
FROM aircx_metric_scan
WHERE term_ordinal = term_count;
