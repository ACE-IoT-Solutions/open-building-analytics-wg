-- Original OBA SQL, MIT. Unknown/excluded state breaks confirmation, not fan activation/history.
CREATE TEMP VIEW stage_islands AS
SELECT *, SUM(CASE WHEN raw IS TRUE THEN 0 ELSE 1 END)
       OVER (PARTITION BY equipment_id, segment ORDER BY t) AS island
FROM stage_predicates;

CREATE TEMP VIEW stage_series AS
SELECT *, CASE WHEN raw IS NULL THEN CAST(NULL AS BOOLEAN)
               WHEN raw IS FALSE THEN FALSE
               ELSE t - MIN(CASE WHEN raw IS TRUE THEN t END)
                    OVER (PARTITION BY equipment_id, segment, island) >= effective_confirmation_seconds
          END AS confirmed
FROM stage_islands;
