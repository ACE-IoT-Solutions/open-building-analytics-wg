-- Exact NUMERIC source boundaries; never float8::numeric.
CREATE FUNCTION sn_elapsed_ge(microseconds numeric, parameter_literal text)
RETURNS boolean LANGUAGE SQL IMMUTABLE STRICT PARALLEL SAFE AS $body$
SELECT (microseconds::text || 'e-6')::numeric >= parameter_literal::numeric
$body$;
CREATE FUNCTION sn_divide_text(n_coefficient numeric, n_scale integer,
                              d_coefficient numeric, d_scale integer)
RETURNS text LANGUAGE SQL IMMUTABLE STRICT PARALLEL SAFE AS $body$
SELECT ((n_coefficient * ('1e-' || n_scale::text)::numeric)
        / (d_coefficient * ('1e-' || d_scale::text)::numeric))::text
$body$;

CREATE FUNCTION sn_seconds(microseconds numeric)
RETURNS double precision LANGUAGE SQL IMMUTABLE STRICT PARALLEL SAFE AS $body$
SELECT (microseconds::text || 'e-6')::numeric::double precision
$body$;
