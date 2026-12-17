-- NISTIR6964 Table3.1 row19; false command comparison skips the subtraction.
CREATE TEMP TABLE apar_predicate AS
SELECT source_row,
       CASE WHEN ABS(oba_fcu_primitive.op_sub(c, 1::DOUBLE PRECISION)) <= ec
            THEN CASE WHEN oba_fcu_primitive.finite_value(oba_fcu_primitive.op_sub(s, sp))
                      THEN oba_fcu_primitive.op_sub(s, sp) >= et END
            ELSE FALSE END AS predicate
FROM apar_ready;
