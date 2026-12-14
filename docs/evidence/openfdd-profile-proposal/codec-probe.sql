BEGIN READ ONLY;
SET LOCAL TIME ZONE 'UTC';
SELECT version();
WITH h(timestamp_utc) AS (VALUES
 ('2026-01-01T00:00:00Z'::timestamptz),
 ('2026-01-01T00:00:00.000001Z'::timestamptz),
 ('2026-01-01T00:00:00.000002Z'::timestamptz)
), stepped AS (
 SELECT timestamp_utc,
   EXTRACT(EPOCH FROM (LEAD(timestamp_utc) OVER (ORDER BY timestamp_utc)-timestamp_utc)) AS dt_seconds
 FROM h
), held AS (
 SELECT timestamp_utc,dt_seconds,
   CASE WHEN dt_seconds IS NULL OR dt_seconds<=0.0 OR dt_seconds>3600.0
        THEN 0.0 ELSE dt_seconds END AS held_seconds
 FROM stepped
), ranked AS (
 SELECT *,SUM(held_seconds) OVER(ORDER BY timestamp_utc ROWS UNBOUNDED PRECEDING) AS streak_elapsed
 FROM held
)
SELECT timestamp_utc,dt_seconds,held_seconds,streak_elapsed,
 pg_typeof(dt_seconds),pg_typeof(held_seconds),pg_typeof(streak_elapsed),
 pg_typeof(1e-06), streak_elapsed>=1e-06 AS hand_microsecond_boundary
FROM ranked;
WITH h(x) AS (VALUES (0.000001::numeric),(0.000001::numeric),(0.0::numeric))
SELECT SUM(x) AS held_total,pg_typeof(SUM(x)),SUM(x)/3600.0 AS hours,
 pg_typeof(SUM(x)/3600.0),pg_typeof(100.0*SUM(x)/SUM(x)) AS fault_pct_type
FROM h;
SELECT pg_typeof(100.0*AVG(x)),100.0*AVG(x)
FROM (VALUES(1::double precision),(0::double precision)) h(x);
SELECT pg_typeof(SQRT(3*3+4*4)),pg_typeof(SQRT(0.1*0.1+0.2*0.2)),
 pg_typeof(SQRT(0.1*0.1+0.2*0.2)+1),
 pg_typeof(SQRT(3*3+4*4)+0.1),pg_typeof(20::double precision+0.1);
ROLLBACK;
