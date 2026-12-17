-- NISTIR6964 row27 retains the table's upper-temperature comparison.
CREATE TEMP TABLE apar_predicate AS
WITH compared AS (
    SELECT source_row, m,
           oba_fcu_primitive.op_add(CASE WHEN r >= o THEN r ELSE o END, et) AS threshold
    FROM apar_ready
)
SELECT source_row, CASE WHEN oba_fcu_primitive.finite_value(threshold)
                       THEN m > threshold END AS predicate FROM compared;
