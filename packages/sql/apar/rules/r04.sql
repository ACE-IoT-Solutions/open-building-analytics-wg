-- NISTIR6964 Table3.1 row4; displayed abs(h-1), without rewriting its tolerance.
CREATE TEMP TABLE apar_predicate AS
SELECT source_row, ABS(oba_fcu_primitive.op_sub(h, 1::DOUBLE PRECISION)) <= eh AS predicate
FROM apar_ready;
