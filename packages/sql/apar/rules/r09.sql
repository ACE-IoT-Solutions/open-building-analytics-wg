-- NISTIR6964 Table3.1 row9; co is a commissioned current setting, not an EWMA.
CREATE TEMP TABLE apar_predicate AS
WITH compared AS (
    SELECT source_row, o, oba_fcu_primitive.op_add(co, et) AS threshold FROM apar_ready
)
SELECT source_row, CASE WHEN oba_fcu_primitive.finite_value(threshold)
                       THEN o > threshold END AS predicate FROM compared;
