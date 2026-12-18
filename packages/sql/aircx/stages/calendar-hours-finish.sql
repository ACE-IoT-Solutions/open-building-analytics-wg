CREATE TEMP TABLE aircx_hour_roundtrips AS
SELECT c.*
FROM aircx_hour_candidates c
JOIN aircx_zone_matches z ON z.point_ordinal=c.point_ordinal
WHERE z.offset_seconds=c.proposed_offset;
CREATE TEMP TABLE aircx_hour_actual AS
SELECT r.*,
       CASE WHEN r.repeated_fold THEN MAX(c.candidate_tick) ELSE MIN(c.candidate_tick) END
           AS hour_tick
FROM aircx_hour_requests r
LEFT JOIN aircx_hour_roundtrips c ON c.row_ordinal=r.row_ordinal
GROUP BY r.row_ordinal,r.local_date,r.local_day_number,r.local_hour,
         r.requested_local_tick,r.repeated_fold;

-- Replacing minute/second on an aware local datetime retains its original fold.
-- For an imaginary rounded hour (a non-hour forward transition), fold0 selects
-- the old offset and fold1 the new one. This is not midpoint/nearest rounding.
CREATE TEMP TABLE aircx_hour_resolved AS
SELECT h.row_ordinal,h.local_date,h.local_hour,h.requested_local_tick,
       COALESCE(h.hour_tick,
           h.requested_local_tick - CASE WHEN h.repeated_fold THEN e.offset_seconds
                                        ELSE e.old_offset END * CAST(1000000 AS BIGINT)) AS hour_tick
FROM aircx_hour_actual h
LEFT JOIN aircx_hour_events e ON h.hour_tick IS NULL AND e.offset_seconds>e.old_offset
    AND CAST(h.requested_local_tick AS DECIMAL(38,0)) >=
        (CAST(e.event_seconds AS DECIMAL(38,0))+e.old_offset)*1000000
    AND CAST(h.requested_local_tick AS DECIMAL(38,0)) <
        (CAST(e.event_seconds AS DECIMAL(38,0))+e.offset_seconds)*1000000;
CREATE TEMP TABLE aircx_hour_offsets AS
SELECT *,CAST((requested_local_tick-hour_tick)/1000000 AS BIGINT) AS hour_offset
FROM aircx_hour_resolved;
CREATE TEMP TABLE aircx_hour_facts AS
SELECT *,CAST(local_date AS TEXT)||'T'||LPAD(CAST(local_hour AS TEXT),2,'0')||':00:00'
       ||CASE WHEN hour_offset<0 THEN '-' ELSE '+' END
       ||LPAD(CAST(CAST(FLOOR(CAST(ABS(hour_offset) AS DECIMAL(38,0))/3600) AS BIGINT) AS TEXT),2,'0')
       ||':'||LPAD(CAST(CAST(FLOOR(CAST(MOD(ABS(hour_offset),3600) AS DECIMAL(38,0))/60)
                                AS BIGINT) AS TEXT),2,'0')
       ||CASE WHEN MOD(ABS(hour_offset),60)=0 THEN ''
              ELSE ':'||LPAD(CAST(MOD(ABS(hour_offset),60) AS TEXT),2,'0') END AS hour_label
FROM aircx_hour_offsets;
