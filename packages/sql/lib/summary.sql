-- Original OBA SQL, MIT. Unknown coverage is never counted as a pass.
CREATE TEMP VIEW totals AS
SELECT COUNT(*) AS rows_count,
       COUNT(CASE WHEN proof IS FALSE THEN 1 END) AS off_count,
       COALESCE(SUM(CASE WHEN proof IS TRUE THEN seconds ELSE 0 END), 0) AS active,
       COALESCE(SUM(CASE WHEN raw IS NOT NULL THEN seconds ELSE 0 END), 0) AS covered,
       COALESCE(SUM(CASE WHEN confirmed IS TRUE THEN seconds ELSE 0 END), 0) AS fault
FROM timeline;

CREATE TEMP VIEW summary AS
SELECT CASE WHEN rows_count = 0 THEN 'not_assessed'
            WHEN off_count = rows_count THEN 'not_applicable'
            WHEN active = 0 OR covered = 0 OR covered / active < "coverageFloor"
              THEN 'not_assessed'
            WHEN fault > 0 THEN 'fault' ELSE 'pass' END AS status,
       CASE WHEN rows_count = 0 THEN 'no_data'
            WHEN off_count = rows_count THEN 'equipment_off'
            WHEN active = 0 THEN 'no_active_time'
            WHEN covered = 0 THEN 'no_coverage'
            WHEN covered / active < "coverageFloor" THEN 'insufficient_coverage'
            ELSE NULL END AS reason,
       CASE WHEN active > 0 AND covered / active < "coverageFloor"
            THEN 0 ELSE fault END AS "faultSeconds",
       covered AS "coveredSeconds", active AS "activeSeconds"
FROM totals CROSS JOIN params;
