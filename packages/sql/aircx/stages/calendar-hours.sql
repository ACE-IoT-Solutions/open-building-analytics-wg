-- Retain transition seconds, including distant sentinel values. Only comparisons
-- against ordinary UTC seconds occur before constructing admitted hour ticks.
CREATE TEMP TABLE aircx_hour_explicit_events AS
SELECT t.event_seconds,z.offset_seconds,
       COALESCE(LAG(z.offset_seconds) OVER (ORDER BY t.event_seconds),prior.offset_seconds)
           AS old_offset
FROM aircx_zone_transitions t
JOIN aircx_zone_types z ON z.type_ordinal=t.type_ordinal
CROSS JOIN (SELECT offset_seconds FROM aircx_zone_types WHERE is_before) prior;
CREATE TEMP TABLE aircx_hour_events AS
SELECT event_seconds,offset_seconds,old_offset FROM aircx_hour_explicit_events
UNION ALL
SELECT e.event_seconds,e.offset_seconds,
       CASE WHEN e.event_kind='start' THEN z.standard_offset ELSE z.daylight_offset END
FROM aircx_footer_events e CROSS JOIN aircx_zone_offsets z
WHERE NOT EXISTS(SELECT 1 FROM aircx_zone_transitions t WHERE t.event_seconds>=e.event_seconds);

CREATE TEMP TABLE aircx_hour_requests AS
SELECT c.row_ordinal,c.local_date,c.local_day_number,
       CAST(FLOOR(CAST(c.local_within_day AS DECIMAL(38,0))/3600000000) AS BIGINT) AS local_hour,
       c.local_tick-MOD(c.local_within_day,CAST(3600000000 AS BIGINT)) AS requested_local_tick,
       EXISTS(SELECT 1 FROM aircx_hour_events event
              WHERE event.offset_seconds < event.old_offset
                AND event.event_seconds <=
                    CAST((c.tick-MOD(c.tick,CAST(1000000 AS BIGINT)))/1000000 AS BIGINT)
                       - CASE WHEN c.tick<0 AND MOD(c.tick,CAST(1000000 AS BIGINT))<>0
                              THEN 1 ELSE 0 END
                AND CAST(event.event_seconds AS DECIMAL(38,0))
                        + (event.old_offset-event.offset_seconds) >
                    CAST((c.tick-MOD(c.tick,CAST(1000000 AS BIGINT)))/1000000 AS BIGINT)
                       - CASE WHEN c.tick<0 AND MOD(c.tick,CAST(1000000 AS BIGINT))<>0
                              THEN 1 ELSE 0 END) AS repeated_fold
FROM aircx_clock_results c;
CREATE TEMP TABLE aircx_hour_candidates AS
SELECT CAST(ROW_NUMBER() OVER (ORDER BY r.row_ordinal,o.offset_seconds) AS BIGINT) AS point_ordinal,
       r.*,o.offset_seconds AS proposed_offset,
       r.requested_local_tick-o.offset_seconds*CAST(1000000 AS BIGINT) AS candidate_tick
FROM aircx_hour_requests r CROSS JOIN aircx_possible_offsets o;
