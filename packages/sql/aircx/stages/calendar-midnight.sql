-- Only selected local-date collectors request boundaries. Ordinary clocks do not
-- fail merely because the following day cannot be represented at year9999.
-- aircx_calendar_config(daily BOOLEAN) is trusted selected-condition metadata.
CREATE TEMP TABLE aircx_midnight_requests AS
SELECT c.row_ordinal, boundary.which_boundary,
       c.local_date + boundary.day_delta AS requested_date,
       c.local_day_number + boundary.day_delta AS requested_day_number
FROM aircx_local_clock_facts c
CROSS JOIN aircx_calendar_config config
CROSS JOIN (VALUES ('start', 0), ('end', 1)) AS boundary(which_boundary, day_delta)
WHERE config.daily AND c.tick IS NOT NULL AND c.local_year BETWEEN 1 AND 9999;

CREATE TEMP TABLE aircx_possible_offsets AS
SELECT DISTINCT offset_seconds FROM aircx_zone_types
UNION
SELECT standard_offset FROM aircx_zone_offsets WHERE has_footer
UNION
SELECT daylight_offset FROM aircx_zone_offsets WHERE has_footer AND has_daylight;

CREATE TEMP TABLE aircx_midnight_candidates AS
SELECT ROW_NUMBER() OVER (
           ORDER BY r.row_ordinal, r.which_boundary, o.offset_seconds
       ) AS point_ordinal,
       r.*, o.offset_seconds AS proposed_offset,
       r.requested_day_number * CAST(86400000000 AS BIGINT)
           - o.offset_seconds * CAST(1000000 AS BIGINT) AS candidate_tick
FROM aircx_midnight_requests r
CROSS JOIN aircx_possible_offsets o
WHERE CAST(EXTRACT(YEAR FROM r.requested_date) AS BIGINT) BETWEEN 1 AND 9999;
-- The engine rebuilds aircx_zone_requests from these candidate ticks, applying
-- the original UTC representation bounds, then invokes calendar-offsets.sql.
-- Offset selection is native and reused unchanged, not a host fold/guess.
