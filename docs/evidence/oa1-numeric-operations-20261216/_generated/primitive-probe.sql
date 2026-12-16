BEGIN READ ONLY;
SELECT version();
COPY (
 SELECT id, pg_typeof(value)::text AS type, scale(value), value::text
 FROM (VALUES
 ('epoch-300', EXTRACT(EPOCH FROM INTERVAL '300 seconds')),
 ('epoch-two-microseconds', EXTRACT(EPOCH FROM INTERVAL '0.000002 seconds')),
 ('rejected-hold-zero', 0.0::numeric),
 ('mixed-held-sum', (SELECT SUM(x) FROM (VALUES (300.000000::numeric),(0.0::numeric)) t(x))),
 ('hours-300', 300.000000::numeric / 3600.0),
 ('hours-two-microseconds', 0.000002::numeric / 3600.0),
 ('zero-hours', 0.0::numeric / 3600.0),
 ('percentage-half', 100.0 * 300.000000::numeric / 600.000000::numeric)
 ) AS probes(id,value)
) TO STDOUT WITH CSV HEADER;
ROLLBACK;
