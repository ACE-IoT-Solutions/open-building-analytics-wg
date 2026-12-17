-- NISTIR6964 Table3.1 row3; a false saturation conjunct skips the subtraction.
CREATE TEMP TABLE apar_predicate AS
SELECT source_row,
       CASE WHEN ABS(oba_fcu_primitive.op_sub(h, 1::DOUBLE PRECISION)) <= eh
            THEN CASE WHEN oba_fcu_primitive.finite_value(oba_fcu_primitive.op_sub(sp, s))
                      THEN oba_fcu_primitive.op_sub(sp, s) >= et END
            ELSE FALSE END AS predicate
FROM apar_ready;
