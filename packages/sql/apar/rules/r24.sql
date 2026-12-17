-- NISTIR6964 Table3.1 row24.
CREATE TEMP TABLE apar_predicate AS
SELECT source_row, d > ed AND d < 1 - ed AND c > ec AS predicate FROM apar_ready;
