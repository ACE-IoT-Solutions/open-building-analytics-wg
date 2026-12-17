-- TN1924 Table2 row25 applies to occupied modes1--5.
CREATE TEMP TABLE apar_predicate AS
WITH compared AS (
    SELECT source_row, et, ABS(oba_fcu_primitive.op_sub(s, sp)) AS deviation FROM apar_ready
)
SELECT source_row, CASE WHEN oba_fcu_primitive.finite_value(deviation)
                       THEN deviation > et END AS predicate FROM compared;
