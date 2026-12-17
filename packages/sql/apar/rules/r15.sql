-- NISTIR6964 Table3.1 row15: O < co - et.
CREATE TEMP TABLE apar_predicate AS
WITH compared AS (
    SELECT source_row, o, oba_fcu_primitive.op_sub(co, et) AS threshold FROM apar_ready
)
SELECT source_row, CASE WHEN oba_fcu_primitive.finite_value(threshold)
                       THEN o < threshold END AS predicate FROM compared;
