-- Finite-input IEEE primitives. Nonfinite intermediate outputs stay INTERNAL.
-- A separate finite consumer rejects dependent nonfinite values; guards may use infinity.
CREATE FUNCTION oba_fcu_primitive.signed_zero(negative boolean)
RETURNS double precision
LANGUAGE SQL IMMUTABLE STRICT PARALLEL SAFE
SET search_path = pg_catalog, oba_fcu_primitive
AS $body$
SELECT CASE WHEN negative THEN '-0'::double precision ELSE '0'::double precision END
$body$;

CREATE FUNCTION oba_fcu_primitive.signed_infinity(negative boolean)
RETURNS double precision
LANGUAGE SQL IMMUTABLE STRICT PARALLEL SAFE
SET search_path = pg_catalog, oba_fcu_primitive
AS $body$
SELECT CASE WHEN negative THEN '-Infinity'::double precision
            ELSE 'Infinity'::double precision END
$body$;

CREATE FUNCTION oba_fcu_primitive.op_mul(a double precision, b double precision)
RETURNS double precision
LANGUAGE SQL IMMUTABLE STRICT PARALLEL SAFE
SET search_path = pg_catalog, oba_fcu_primitive
AS $body$
WITH p AS MATERIALIZED (
    SELECT * FROM oba_fcu_primitive.operands(a, b)
), flags AS MATERIALIZED (
    SELECT *, oba_fcu_primitive.underflow_mul(av, bv) AS rounds_zero,
           oba_fcu_primitive.overflow_mul(av, bv) AS rounds_infinity FROM p
)
SELECT CASE WHEN NOT finite THEN NULL::double precision
            WHEN rounds_zero THEN oba_fcu_primitive.signed_zero(an <> bn)
            WHEN rounds_infinity THEN oba_fcu_primitive.signed_infinity(an <> bn)
            ELSE av * bv END
FROM flags
$body$;

CREATE FUNCTION oba_fcu_primitive.op_div(a double precision, b double precision)
RETURNS double precision
LANGUAGE SQL IMMUTABLE STRICT PARALLEL SAFE
SET search_path = pg_catalog, oba_fcu_primitive
AS $body$
WITH p AS MATERIALIZED (
    SELECT * FROM oba_fcu_primitive.operands(a, b)
), flags AS MATERIALIZED (
    SELECT *, oba_fcu_primitive.underflow_div(av, bv) AS rounds_zero,
           oba_fcu_primitive.overflow_div(av, bv) AS rounds_infinity FROM p
)
SELECT CASE WHEN NOT finite THEN NULL::double precision
            WHEN bm = 0 THEN CASE WHEN am = 0 THEN 'NaN'::double precision
                                  ELSE oba_fcu_primitive.signed_infinity(an <> bn) END
            WHEN rounds_zero THEN oba_fcu_primitive.signed_zero(an <> bn)
            WHEN rounds_infinity THEN oba_fcu_primitive.signed_infinity(an <> bn)
            ELSE av / bv END
FROM flags
$body$;

CREATE FUNCTION oba_fcu_primitive.op_addsub(
    a double precision, b double precision, subtract_b boolean
)
RETURNS double precision
LANGUAGE SQL IMMUTABLE STRICT PARALLEL SAFE
SET search_path = pg_catalog, oba_fcu_primitive
AS $body$
WITH p AS MATERIALIZED (
    SELECT * FROM oba_fcu_primitive.operands(a, b)
), flags AS MATERIALIZED (
    SELECT *, oba_fcu_primitive.overflow_addsub(av, bv, subtract_b) AS rounds_infinity
    FROM p
)
SELECT CASE WHEN NOT finite THEN NULL::double precision
            WHEN rounds_infinity THEN oba_fcu_primitive.signed_infinity(an)
            WHEN subtract_b THEN av - bv ELSE av + bv END
FROM flags
$body$;

CREATE FUNCTION oba_fcu_primitive.op_add(a double precision, b double precision)
RETURNS double precision
LANGUAGE SQL IMMUTABLE STRICT PARALLEL SAFE
SET search_path = pg_catalog, oba_fcu_primitive
AS $body$
SELECT oba_fcu_primitive.op_addsub(a, b, FALSE)
$body$;

CREATE FUNCTION oba_fcu_primitive.op_sub(a double precision, b double precision)
RETURNS double precision
LANGUAGE SQL IMMUTABLE STRICT PARALLEL SAFE
SET search_path = pg_catalog, oba_fcu_primitive
AS $body$
SELECT oba_fcu_primitive.op_addsub(a, b, TRUE)
$body$;
