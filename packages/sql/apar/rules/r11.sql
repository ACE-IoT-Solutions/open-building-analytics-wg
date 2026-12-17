-- NISTIR6964 Table3.1 row11: S > (M + fs) + et.
CREATE TEMP TABLE apar_predicate AS
WITH compared AS (
    SELECT source_row, s,
           oba_fcu_primitive.op_add(oba_fcu_primitive.op_add(m, fs), et) AS threshold
    FROM apar_ready
)
SELECT source_row, CASE WHEN oba_fcu_primitive.finite_value(threshold)
                       THEN s > threshold END AS predicate FROM compared;
