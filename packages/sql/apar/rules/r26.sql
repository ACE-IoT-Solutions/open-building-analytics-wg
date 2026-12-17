-- NISTIR6964 row26, not the swapped Appendix1 implementation number.
CREATE TEMP TABLE apar_predicate AS
WITH compared AS (
    SELECT source_row, m,
           oba_fcu_primitive.op_sub(CASE WHEN r <= o THEN r ELSE o END, et) AS threshold
    FROM apar_ready
)
SELECT source_row, CASE WHEN oba_fcu_primitive.finite_value(threshold)
                       THEN m < threshold END AS predicate FROM compared;
