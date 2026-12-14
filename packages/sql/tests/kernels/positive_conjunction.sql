-- Original OBA SQL, MIT. Synthetic teaching predicate; not a catalog rule.
CREATE TEMP VIEW stage_predicates AS
SELECT c.*, CASE WHEN predicate_ready THEN a.mean > 0 AND b.mean > 0 ELSE CAST(NULL AS BOOLEAN) END AS raw
FROM stage_evaluation c LEFT JOIN stage_means a
ON a.equipment_id = c.equipment_id AND a.row_index = c.row_index AND a.role = 'temperature_a'
LEFT JOIN stage_means b
ON b.equipment_id = c.equipment_id AND b.row_index = c.row_index AND b.role = 'temperature_b';
