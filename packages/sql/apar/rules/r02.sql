-- TN1924 Table2 row2; separation and nonzero-denominator eligibility precede this stage.
CREATE TEMP TABLE apar_predicate AS
WITH compared AS (
    SELECT source_row, ef,
           ABS(oba_fcu_primitive.op_sub(oba_fcu_primitive.op_div(
               oba_fcu_primitive.op_sub(m, r), oba_fcu_primitive.op_sub(o, r)), fmin))
               AS deviation
    FROM apar_ready
)
SELECT source_row, CASE WHEN oba_fcu_primitive.finite_value(deviation)
                       THEN deviation > ef END AS predicate FROM compared;
