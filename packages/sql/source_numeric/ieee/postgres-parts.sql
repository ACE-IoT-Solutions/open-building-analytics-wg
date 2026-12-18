-- Private source prototype; execute only in a new owned qualification database.
-- No extension/foreign arithmetic. Float operands are never cast to NUMERIC.
CREATE SCHEMA oba_fcu_primitive;

CREATE FUNCTION oba_fcu_primitive.parts(x double precision)
RETURNS TABLE (
    negative boolean, exponent_bits integer, mantissa bigint,
    binary_exponent integer, finite boolean
)
LANGUAGE SQL IMMUTABLE STRICT PARALLEL SAFE
SET search_path = pg_catalog, oba_fcu_primitive
AS $body$
WITH bytes AS MATERIALIZED (
    SELECT pg_catalog.float8send(x) AS wire
), decoded AS MATERIALIZED (
    SELECT (pg_catalog.get_byte(wire, 0) & 128) <> 0 AS negative,
           ((pg_catalog.get_byte(wire, 0) & 127) << 4)
             | (pg_catalog.get_byte(wire, 1) >> 4) AS exponent_bits,
           ((pg_catalog.get_byte(wire, 1)::bigint & 15) << 48)
             + (pg_catalog.get_byte(wire, 2)::bigint << 40)
             + (pg_catalog.get_byte(wire, 3)::bigint << 32)
             + (pg_catalog.get_byte(wire, 4)::bigint << 24)
             + (pg_catalog.get_byte(wire, 5)::bigint << 16)
             + (pg_catalog.get_byte(wire, 6)::bigint << 8)
             + pg_catalog.get_byte(wire, 7)::bigint AS fraction
    FROM bytes
)
SELECT negative, exponent_bits,
       CASE WHEN exponent_bits = 2047 THEN NULL::bigint
            WHEN exponent_bits = 0 THEN fraction
            ELSE fraction + 4503599627370496::bigint END,
       CASE WHEN exponent_bits = 2047 THEN NULL::integer
            WHEN exponent_bits = 0 THEN -1074 ELSE exponent_bits - 1075 END,
       exponent_bits < 2047
FROM decoded
$body$;

CREATE FUNCTION oba_fcu_primitive.operands(a double precision, b double precision)
RETURNS TABLE (
    av double precision, bv double precision, an boolean, bn boolean,
    ab integer, bb integer, am bigint, bm bigint, ae integer, be integer,
    finite boolean
)
LANGUAGE SQL IMMUTABLE STRICT PARALLEL SAFE
SET search_path = pg_catalog, oba_fcu_primitive
AS $body$
WITH typed AS MATERIALIZED (SELECT a AS av, b AS bv)
SELECT typed.av, typed.bv, pa.negative, pb.negative,
       pa.exponent_bits, pb.exponent_bits, pa.mantissa, pb.mantissa,
       pa.binary_exponent, pb.binary_exponent, pa.finite AND pb.finite
FROM typed
CROSS JOIN LATERAL oba_fcu_primitive.parts(typed.av) AS pa
CROSS JOIN LATERAL oba_fcu_primitive.parts(typed.bv) AS pb
$body$;

CREATE FUNCTION oba_fcu_primitive.pow2(n integer)
RETURNS numeric
LANGUAGE SQL IMMUTABLE STRICT PARALLEL SAFE
SET search_path = pg_catalog, oba_fcu_primitive
AS $body$
WITH RECURSIVE powers(i, value) AS (
    SELECT 0, 1::numeric
    UNION ALL
    SELECT i + 1, value * 2::numeric FROM powers
    WHERE i < n AND n BETWEEN 0 AND 106
)
SELECT value FROM powers WHERE i = n AND n BETWEEN 0 AND 106
$body$;

CREATE FUNCTION oba_fcu_primitive.finite_value(x double precision)
RETURNS boolean
LANGUAGE SQL IMMUTABLE STRICT PARALLEL SAFE
SET search_path = pg_catalog, oba_fcu_primitive
AS $body$
SELECT finite FROM oba_fcu_primitive.parts(x)
$body$;
