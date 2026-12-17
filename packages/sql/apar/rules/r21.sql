-- NISTIR6964 Table3.1 row21; command comparisons have no thermal arithmetic.
CREATE TEMP TABLE apar_predicate AS
SELECT source_row, c > ec AND h > eh AND d > ed AND d < 1 - ed AS predicate
FROM apar_ready;
