-- Original OBA SQL, MIT. Synthetic teaching predicate; not a catalog rule.
CREATE TEMP VIEW stage_predicates AS
SELECT c.*, CASE WHEN predicate_ready THEN m.mean > 0 ELSE CAST(NULL AS BOOLEAN) END AS raw
FROM stage_evaluation c LEFT JOIN stage_means m
ON m.equipment_id = c.equipment_id AND m.row_index = c.row_index AND m.role = 'temperature';
