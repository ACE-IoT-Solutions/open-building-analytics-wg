CREATE TEMP TABLE aircx_midnight_roundtrips AS
SELECT c.*, z.offset_seconds AS actual_offset
FROM aircx_midnight_candidates c
JOIN aircx_zone_matches z ON z.point_ordinal = c.point_ordinal
WHERE c.candidate_tick BETWEEN CAST(-62135596800000000 AS BIGINT)
                           AND CAST(253402300799999999 AS BIGINT)
      AND z.offset_seconds = c.proposed_offset;

CREATE TEMP TABLE aircx_midnight_results AS
SELECT r.row_ordinal, r.which_boundary,
       COUNT(c.candidate_tick) AS candidate_count,
       MIN(c.candidate_tick) AS midnight_tick
FROM aircx_midnight_requests r
LEFT JOIN aircx_midnight_roundtrips c ON c.row_ordinal = r.row_ordinal
                                    AND c.which_boundary = r.which_boundary
GROUP BY r.row_ordinal, r.which_boundary;

CREATE TEMP TABLE aircx_clock_results AS
SELECT c.*, start.midnight_tick AS start_midnight,
       finish.midnight_tick AS end_midnight,
       CASE WHEN c.clock_error IS NOT NULL THEN c.clock_error
            WHEN c.local_year NOT BETWEEN 1 AND 9999 THEN 'unsupported_clock'
            WHEN config.daily AND (COALESCE(start.candidate_count, 0) <> 1
                              OR COALESCE(finish.candidate_count, 0) <> 1)
                 THEN 'unsupported_clock'
            WHEN c.previous_tick IS NOT NULL AND c.tick <= c.previous_tick THEN 'invalid_timestamp'
            ELSE CAST(NULL AS TEXT) END AS error_code
FROM (
    SELECT f.*, LAG(f.tick) OVER (ORDER BY f.row_ordinal) AS previous_tick
    FROM aircx_local_clock_facts f
) c
CROSS JOIN aircx_calendar_config config
LEFT JOIN aircx_midnight_results start ON start.row_ordinal = c.row_ordinal
                                      AND start.which_boundary = 'start'
LEFT JOIN aircx_midnight_results finish ON finish.row_ordinal = c.row_ordinal
                                       AND finish.which_boundary = 'end';
-- Read errors ORDER BY row_ordinal LIMIT1 only after both original and local
-- representation checks. Shape/identity phases already preceded all clock work.
