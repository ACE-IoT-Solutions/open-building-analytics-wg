-- NISTIR6964 Table3.1 row10: abs(O - M) > et.
CREATE TEMP TABLE apar_predicate AS
WITH compared AS (
    SELECT source_row, et, ABS(oba_fcu_primitive.op_sub(o, m)) AS deviation FROM apar_ready
)
SELECT source_row, CASE WHEN oba_fcu_primitive.finite_value(deviation)
                       THEN deviation > et END AS predicate FROM compared;
