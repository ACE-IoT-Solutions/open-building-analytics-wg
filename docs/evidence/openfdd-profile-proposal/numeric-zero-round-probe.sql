-- Primitive codec/type evidence only; no FDD template or rule evaluated.
BEGIN READ ONLY;
SELECT (0.0::numeric)::text AS case_zero,
 (SUM(x)/3600.0)::text AS summed_zero_hours, scale(SUM(x)/3600.0),
 (100.0*SUM(x)/NULLIF(SUM(x),0.0))::text AS null_percent
FROM (VALUES(0.0::numeric),(0.0::numeric)) h(x);
SELECT round(0.125::numeric,2),round(-0.125::numeric,2),
 pg_typeof(SQRT(3*3+4*4)+0.1),pg_typeof(SQRT(0.1*0.1+0.2*0.2)+1);
ROLLBACK;
