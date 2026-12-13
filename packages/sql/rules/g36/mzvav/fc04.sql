-- Count events in (t-W,t], retaining the value preceding the left endpoint.
CREATE TEMP VIEW predicates AS
SELECT a.*,
       CASE WHEN mode_suppressed OR NOT COALESCE(valid, FALSE) OR t - started < "holdoffSeconds"
                 OR t - history_started < "windowSeconds" THEN CAST(NULL AS BOOLEAN)
       ELSE (SELECT COUNT(*) FROM windows b
             WHERE b.equipment_id = a.equipment_id AND b.segment = a.segment
               AND b.t > a.t - a."windowSeconds" AND b.t <= a.t
               AND b.signal_value <> b.prior_signal) > "maxTransitions"
       END AS raw
FROM windows a;
