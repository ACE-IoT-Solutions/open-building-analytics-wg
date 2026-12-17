-- NISTIR6964 Table3.1 row23.
CREATE TEMP TABLE apar_predicate AS
SELECT source_row, h > eh AND d > ed AS predicate FROM apar_ready;
