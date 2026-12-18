-- Held counts exclude gaps/endpoints; observation aggregates retain endpoint facts.
CREATE TEMP TABLE vpc_totals AS
SELECT COUNT(*) AS row_count,
       COALESCE(SUM(CASE WHEN occupied = 1 AND hold_seconds > 0
                         THEN 60000000::BIGINT ELSE 0::BIGINT END), 0) AS active_ticks,
       COALESCE(SUM(CASE WHEN raw IS NOT NULL AND hold_seconds > 0
                         THEN 60000000::BIGINT ELSE 0::BIGINT END), 0) AS covered_ticks,
       COALESCE(SUM(CASE WHEN raw IS TRUE AND hold_seconds > 0
                         THEN 60000000::BIGINT ELSE 0::BIGINT END), 0) AS fault_ticks,
       COALESCE(SUM(CASE WHEN occupied IS NULL AND hold_seconds > 0
                         THEN 60000000::BIGINT ELSE 0::BIGINT END), 0) AS unknown_ticks,
       COALESCE(SUM(CASE WHEN occupied = 0 AND hold_seconds > 0 THEN 1 ELSE 0 END), 0)
           AS unoccupied_intervals,
       COALESCE(MIN(CASE WHEN hold_seconds > 0 THEN
                        CASE row_reason WHEN 'unknown_occupancy' THEN 1
                                        WHEN 'arithmetic_unavailable' THEN 2
                                        WHEN 'missing_required_input' THEN 3
                                        WHEN 'input_ineligible' THEN 4
                                        WHEN 'occupied_warmup' THEN 5 END END), 0)
           AS unresolved_rank,
       COALESCE(MAX(upper_cusum), 0::DOUBLE PRECISION) AS upper_peak,
       COALESCE(MIN(lower_cusum), 0::DOUBLE PRECISION) AS lower_peak,
       COALESCE(SUM(CASE WHEN upper_crossing THEN 1 ELSE 0 END), 0) AS upper_crossing_count,
       COALESCE(SUM(CASE WHEN lower_crossing THEN 1 ELSE 0 END), 0) AS lower_crossing_count,
       COALESCE(SUM(CASE WHEN raw IS NOT NULL THEN 1 ELSE 0 END), 0) AS valid_sample_count
FROM vpc_results;

CREATE TEMP TABLE vpc_durations AS
SELECT *, active_ticks::DOUBLE PRECISION / 1000000::DOUBLE PRECISION AS active_seconds,
          covered_ticks::DOUBLE PRECISION / 1000000::DOUBLE PRECISION AS covered_seconds,
          fault_ticks::DOUBLE PRECISION / 1000000::DOUBLE PRECISION AS fault_seconds,
          unknown_ticks::DOUBLE PRECISION / 1000000::DOUBLE PRECISION AS unknown_seconds
FROM vpc_totals;

CREATE TEMP TABLE vpc_summary AS
SELECT d.*,
       CASE WHEN row_count = 0 THEN 'not_assessed'
            WHEN fault_ticks > 0 THEN 'fault'
            WHEN covered_ticks > 0
                 AND oba_fcu_primitive.op_div(covered_seconds, active_seconds) >= p.coverage_floor
            THEN 'pass'
            WHEN covered_ticks = 0 AND unresolved_rank = 0
                 AND active_ticks = 0 AND unoccupied_intervals > 0 THEN 'not_applicable'
            ELSE 'not_assessed' END AS status,
       CASE WHEN row_count = 0 THEN 'no_data'
            WHEN fault_ticks > 0 THEN NULL
            WHEN covered_ticks > 0 THEN
                 CASE WHEN oba_fcu_primitive.op_div(covered_seconds, active_seconds) >= p.coverage_floor
                      THEN NULL ELSE 'insufficient_coverage' END
            WHEN unresolved_rank = 1 THEN 'unknown_occupancy'
            WHEN unresolved_rank = 2 THEN 'arithmetic_unavailable'
            WHEN unresolved_rank = 3 THEN 'missing_required_input'
            WHEN unresolved_rank = 4 THEN 'input_ineligible'
            WHEN unresolved_rank = 5 THEN 'occupied_warmup'
            WHEN active_ticks > 0 THEN 'no_coverage'
            WHEN unoccupied_intervals > 0 THEN 'unoccupied'
            ELSE 'no_active_time' END AS reason
FROM vpc_durations d CROSS JOIN vpc_params p;
