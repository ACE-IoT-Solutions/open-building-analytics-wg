-- NISTIR6964 Table3.1 row14.
CREATE TEMP TABLE apar_predicate AS
SELECT source_row, ABS(oba_fcu_primitive.op_sub(c, 1::DOUBLE PRECISION)) <= ec AS predicate
FROM apar_ready;
