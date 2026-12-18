-- aircx_zone_transitions(event_seconds BIGINT,type_ordinal BIGINT)
-- aircx_zone_types(type_ordinal BIGINT,offset_seconds BIGINT,is_before BOOLEAN)
-- retain original transition seconds. A distant TZif sentinel is never multiplied
-- into a microsecond BIGINT or rounded into a floating timestamp.
CREATE TEMP TABLE aircx_zone_seconds AS
SELECT *, CAST((tick - MOD(tick, CAST(1000000 AS BIGINT))) / 1000000 AS BIGINT)
          - CASE WHEN tick < 0 AND MOD(tick, CAST(1000000 AS BIGINT)) <> 0 THEN 1 ELSE 0 END
          AS utc_seconds
FROM aircx_zone_requests;

CREATE TEMP TABLE aircx_zone_last AS
SELECT MAX(event_seconds) AS last_explicit FROM aircx_zone_transitions;

CREATE TEMP TABLE aircx_zone_candidates AS
SELECT c.point_ordinal, t.event_seconds, z.offset_seconds, 0 AS source_order
FROM aircx_zone_seconds c
JOIN aircx_zone_transitions t ON t.event_seconds <= c.utc_seconds
JOIN aircx_zone_types z ON z.type_ordinal = t.type_ordinal
UNION ALL
SELECT c.point_ordinal, t.event_seconds, t.offset_seconds, 1 AS source_order
FROM aircx_zone_seconds c
CROSS JOIN aircx_zone_last last
JOIN aircx_footer_events t ON t.event_seconds <= c.utc_seconds
    AND (last.last_explicit IS NULL OR t.event_seconds > last.last_explicit);

CREATE TEMP TABLE aircx_zone_matches AS
WITH ranked AS (
    SELECT *, ROW_NUMBER() OVER (
        PARTITION BY point_ordinal ORDER BY event_seconds DESC, source_order DESC
    ) AS selected
    FROM aircx_zone_candidates
)
SELECT c.*, CASE WHEN f.has_footer AND NOT f.has_daylight AND
                       (last.last_explicit IS NULL OR c.utc_seconds > last.last_explicit)
                THEN f.standard_offset
                ELSE COALESCE(r.offset_seconds, prior_type.offset_seconds) END AS offset_seconds
FROM aircx_zone_seconds c
CROSS JOIN aircx_zone_last last
CROSS JOIN aircx_zone_offsets f
CROSS JOIN (SELECT offset_seconds FROM aircx_zone_types WHERE is_before) prior_type
LEFT JOIN ranked r ON r.point_ordinal = c.point_ordinal AND r.selected = 1;

