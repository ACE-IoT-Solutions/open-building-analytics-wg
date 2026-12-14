-- Original OBA SQL, MIT. Unknown state/proof cannot improve applicability or coverage.
CREATE TEMP VIEW stage_totals AS
SELECT COUNT(*) AS row_count, COUNT(CASE WHEN proof IS FALSE THEN 1 END) AS off_count,
       COALESCE(SUM(CASE WHEN proof IS TRUE THEN seconds ELSE 0 END), 0) AS running_seconds,
       COALESCE(SUM(CASE WHEN proof IS TRUE AND supported IS FALSE THEN seconds ELSE 0 END), 0) AS excluded_seconds,
       COALESCE(SUM(CASE WHEN proof IS NULL THEN seconds ELSE 0 END), 0) AS unknown_proof_seconds,
       COALESCE(SUM(CASE WHEN proof IS TRUE AND supported IS NOT FALSE THEN seconds ELSE 0 END), 0) AS active,
       COALESCE(SUM(CASE WHEN raw IS NOT NULL THEN seconds ELSE 0 END), 0) AS covered,
       COALESCE(SUM(CASE WHEN confirmed IS TRUE THEN seconds ELSE 0 END), 0) AS fault
FROM stage_series;

CREATE TEMP VIEW stage_summary_reasons AS
SELECT *, CASE WHEN row_count = 0 THEN 'no_data'
               WHEN row_count = off_count THEN 'equipment_off'
               WHEN has_gate AND running_seconds > 0 AND running_seconds = excluded_seconds
                    AND unknown_proof_seconds = 0 THEN 'operating_state_not_applicable'
               WHEN active = 0 THEN 'no_active_time'
               WHEN covered = 0 THEN 'no_coverage'
               WHEN covered / NULLIF(active, 0) < coverage_floor THEN 'insufficient_coverage'
               ELSE NULL END AS assessment_reason
FROM stage_totals CROSS JOIN stage_config;

CREATE TEMP VIEW stage_summary AS
SELECT CASE WHEN assessment_reason IN ('equipment_off', 'operating_state_not_applicable')
              THEN 'not_applicable'
            WHEN assessment_reason IS NOT NULL THEN 'not_assessed'
            WHEN fault > 0 THEN 'fault' ELSE 'pass' END AS status,
       assessment_reason AS reason,
       active AS "activeSeconds", covered AS "coveredSeconds",
       CASE WHEN assessment_reason = 'insufficient_coverage' THEN 0 ELSE fault END AS "faultSeconds"
FROM stage_summary_reasons;
