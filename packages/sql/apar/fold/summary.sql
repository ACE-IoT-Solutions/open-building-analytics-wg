-- Only original admitted forward links contribute to duration or reason evidence.
CREATE TEMP TABLE apar_totals AS
SELECT COUNT(*) AS observation_count,
       COALESCE(SUM(held_seconds), 0::DOUBLE PRECISION) AS admitted_seconds,
       COALESCE(SUM(CASE WHEN active THEN held_seconds ELSE 0 END), 0::DOUBLE PRECISION)
           AS active_seconds,
       COALESCE(SUM(CASE WHEN raw IS NOT NULL THEN held_seconds ELSE 0 END),
                0::DOUBLE PRECISION) AS covered_seconds,
       COALESCE(SUM(CASE WHEN confirmed IS TRUE THEN held_seconds ELSE 0 END),
                0::DOUBLE PRECISION) AS fault_seconds
FROM apar_results;

CREATE TEMP TABLE apar_reason_evidence AS
SELECT DISTINCT reason FROM apar_results WHERE held_seconds > 0;

CREATE TEMP TABLE apar_summary AS
SELECT active_seconds, covered_seconds, fault_seconds,
       CASE WHEN fault_seconds > 0 THEN 'fault'
            WHEN covered_seconds > 0 THEN 'pass' ELSE 'not_assessed' END AS status,
       CASE WHEN observation_count = 0 THEN 'no_data'
            WHEN admitted_seconds = 0 THEN 'no_active_time'
            WHEN fault_seconds > 0 OR covered_seconds > 0 THEN NULL
            WHEN active_seconds > 0 THEN COALESCE((
                SELECT reason FROM apar_reason_evidence
                WHERE reason IN ('unrepresentable_arithmetic', 'unknown_context',
                    'missing_required_input', 'input_ineligible', 'occupancy_delay',
                    'mode_delay', 'transition_window_warmup', 'no_coverage')
                ORDER BY CASE reason WHEN 'unrepresentable_arithmetic' THEN 1
                                     WHEN 'unknown_context' THEN 2
                                     WHEN 'missing_required_input' THEN 3
                                     WHEN 'input_ineligible' THEN 4
                                     WHEN 'occupancy_delay' THEN 5
                                     WHEN 'mode_delay' THEN 6
                                     WHEN 'transition_window_warmup' THEN 7
                                     ELSE 8 END LIMIT 1), 'no_coverage')
            ELSE COALESCE((
                SELECT reason FROM apar_reason_evidence
                WHERE reason IN ('unknown_occupancy', 'unsupported_operating_mode', 'unoccupied')
                ORDER BY CASE reason WHEN 'unknown_occupancy' THEN 1
                                     WHEN 'unsupported_operating_mode' THEN 2 ELSE 3 END
                LIMIT 1), 'no_active_time') END AS reason
FROM apar_totals;
