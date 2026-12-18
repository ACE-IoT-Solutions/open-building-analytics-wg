-- One scoped reduction, in declared member order. Caller installs source DATA in
-- aircx_scope(row_ordinal, cohort_id), aircx_members(cohort_id, member_ordinal,
-- canonical_unit, source_unit, column_ordinal), and aircx_cells(row_ordinal,
-- column_ordinal, value DOUBLE PRECISION). Rebuild these stage tables per scope;
-- skipped/unselected cohorts are absent, so their arithmetic is never attempted.
CREATE TEMP TABLE aircx_scoped_members AS
SELECT q.row_ordinal, m.cohort_id, m.member_ordinal,
       m.canonical_unit, m.source_unit, c.value,
       CASE WHEN c.value IS NULL OR (oba_fcu_primitive.finite_value(c.value) IS NOT TRUE) THEN FALSE
            WHEN m.canonical_unit = '%' AND NOT (c.value >= 0 AND c.value <= 100) THEN FALSE
            WHEN m.canonical_unit = '1' AND c.value <> 0 AND c.value <> 1 THEN FALSE
            ELSE TRUE END AS known
FROM aircx_scope q
JOIN aircx_members m ON m.cohort_id = q.cohort_id
LEFT JOIN aircx_cells c ON c.row_ordinal = q.row_ordinal
                      AND c.column_ordinal = m.column_ordinal;

CREATE TEMP TABLE aircx_cohort_completeness AS
SELECT row_ordinal, cohort_id, COUNT(*) AS member_count,
       MIN(CASE WHEN known THEN 1 ELSE 0 END) = 1 AS complete
FROM aircx_scoped_members
GROUP BY row_ordinal, cohort_id;

CREATE TEMP TABLE aircx_member_first_operation AS
SELECT m.*, k.complete, k.member_count,
       CASE WHEN NOT k.complete THEN CAST(NULL AS DOUBLE PRECISION)
            WHEN source_unit = '°F' OR source_unit = '°F difference'
                 THEN oba_fcu_primitive.op_mul(value, CAST(1.8 AS DOUBLE PRECISION))
            WHEN source_unit = 'inH2O'
                 THEN oba_fcu_primitive.op_div(value, CAST(249.08891 AS DOUBLE PRECISION))
            WHEN source_unit = 'psi'
                 THEN oba_fcu_primitive.op_div(value, CAST(6894.757293168 AS DOUBLE PRECISION))
            ELSE value END AS first_value
FROM aircx_scoped_members m
JOIN aircx_cohort_completeness k USING (row_ordinal, cohort_id);

CREATE TEMP TABLE aircx_converted_members AS
SELECT m.*,
       CASE WHEN NOT complete OR (oba_fcu_primitive.finite_value(first_value) IS NOT TRUE)
                 THEN CAST(NULL AS DOUBLE PRECISION)
            WHEN source_unit = '°F'
                 THEN oba_fcu_primitive.op_add(first_value, CAST(32 AS DOUBLE PRECISION))
            ELSE first_value END AS converted
FROM aircx_member_first_operation m;

CREATE TEMP TABLE aircx_cohort_scan AS
WITH RECURSIVE ordered_scan AS (
    SELECT row_ordinal, cohort_id, member_count, complete,
           CAST(0 AS BIGINT) AS member_ordinal,
           CAST(0 AS DOUBLE PRECISION) AS total, FALSE AS arithmetic_failed
    FROM aircx_cohort_completeness
    UNION ALL
    SELECT s.row_ordinal, s.cohort_id, s.member_count, s.complete,
           m.member_ordinal,
           CASE WHEN NOT s.complete OR s.arithmetic_failed
                     OR (oba_fcu_primitive.finite_value(m.converted) IS NOT TRUE)
                THEN CAST(NULL AS DOUBLE PRECISION)
                ELSE oba_fcu_primitive.op_add(s.total, m.converted) END,
           s.arithmetic_failed OR (
               s.complete AND (
                   (oba_fcu_primitive.finite_value(m.converted) IS NOT TRUE)
                   OR (oba_fcu_primitive.finite_value(
                       oba_fcu_primitive.op_add(s.total, m.converted)
                   ) IS NOT TRUE)
               )
           )
    FROM ordered_scan s
    JOIN aircx_converted_members m ON m.row_ordinal = s.row_ordinal
        AND m.cohort_id = s.cohort_id AND m.member_ordinal = s.member_ordinal + 1
)
SELECT * FROM ordered_scan;

CREATE TEMP TABLE aircx_cohort_results AS
SELECT row_ordinal, cohort_id, member_count,
       CASE WHEN NOT complete OR arithmetic_failed THEN CAST(NULL AS DOUBLE PRECISION)
            ELSE oba_fcu_primitive.op_div(total, CAST(member_count AS DOUBLE PRECISION)) END
            AS mean_value,
       CASE WHEN NOT complete THEN 'missing_evidence'
            WHEN arithmetic_failed THEN 'arithmetic_unavailable'
            ELSE CAST(NULL AS TEXT) END AS reason
FROM aircx_cohort_scan
WHERE member_ordinal = member_count;
