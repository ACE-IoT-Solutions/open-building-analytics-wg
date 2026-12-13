-- Current observations have no held-forward overlap with [t-W,t).
CREATE TEMP VIEW predicates AS
SELECT a.*,
       CASE WHEN NOT COALESCE(valid, FALSE) OR t - started < "holdoffSeconds"
                 OR t - history_started < "windowSeconds" THEN CAST(NULL AS BOOLEAN)
       ELSE (SELECT MAX(b.signal_value) - MIN(b.signal_value) FROM windows b
             WHERE b.equipment_id = a.equipment_id AND b.segment = a.segment
               AND b.t < a.t AND b.next_t > a.t - a."windowSeconds") <= "rangeTolerance"
       END AS raw
FROM windows a;
