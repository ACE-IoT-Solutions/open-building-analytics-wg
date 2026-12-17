-- OBA known-hour reducer with NISTIR6964 Table3.1 row28 threshold.
CREATE TEMP TABLE apar_predicate AS
SELECT source_row, transition_count > maximum_transitions AS predicate FROM apar_ready;
