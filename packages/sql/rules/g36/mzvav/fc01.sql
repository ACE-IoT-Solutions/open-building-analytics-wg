-- Pressure mean uses held-forward overlap, not an unweighted sample average.
CREATE TEMP VIEW predicates AS
SELECT a.*,
       CASE WHEN mode_suppressed OR NOT COALESCE(valid, FALSE) OR t - started < "holdoffSeconds"
                 OR t - history_started < "smoothingSeconds" THEN CAST(NULL AS BOOLEAN)
       ELSE
         (CASE WHEN "smoothingSeconds" = 0 THEN signal_value
          ELSE (SELECT SUM(b.signal_value *
                       (LEAST(b.next_t, a.t) - GREATEST(b.t, a.t - a."smoothingSeconds")))
                FROM windows b
                WHERE b.equipment_id = a.equipment_id AND b.segment = a.segment
                  AND b.t < a.t AND b.next_t > a.t - a."smoothingSeconds")
                / NULLIF("smoothingSeconds", 0) END)
          < discharge_air_static_pressure_setpoint - "pressureError"
         AND supply_fan_speed_command >= "fullLoadThreshold" - "fanSpeedError"
       END AS raw
FROM windows a;
