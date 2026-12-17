-- NISTIR6964 Table3.1 row22.
CREATE TEMP TABLE apar_predicate AS
SELECT source_row, h > eh AND c > ec AS predicate FROM apar_ready;
