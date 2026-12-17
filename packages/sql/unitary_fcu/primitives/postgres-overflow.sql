-- Exact nearest/ties-even infinity predicates. IEEE-OVERFLOW-DESIGN.md defines T.
CREATE FUNCTION oba_fcu_primitive.overflow_mul(a double precision, b double precision)
RETURNS boolean
LANGUAGE SQL IMMUTABLE STRICT PARALLEL SAFE
SET search_path = pg_catalog, oba_fcu_primitive
AS $body$
WITH p AS MATERIALIZED (
    SELECT *, 970 - ae - be AS k FROM oba_fcu_primitive.operands(a, b)
)
SELECT CASE WHEN NOT finite THEN NULL::boolean
            WHEN am = 0 OR bm = 0 THEN FALSE
            WHEN k >= 53 THEN FALSE
            WHEN k <= -54 THEN TRUE
            WHEN k >= 0 THEN am::numeric * bm::numeric >=
                18014398509481983::numeric * oba_fcu_primitive.pow2(k)
            ELSE am::numeric * bm::numeric * oba_fcu_primitive.pow2(-k)
                >= 18014398509481983::numeric END
FROM p
$body$;

CREATE FUNCTION oba_fcu_primitive.overflow_div(a double precision, b double precision)
RETURNS boolean
LANGUAGE SQL IMMUTABLE STRICT PARALLEL SAFE
SET search_path = pg_catalog, oba_fcu_primitive
AS $body$
WITH p AS MATERIALIZED (
    SELECT *, ae - be - 970 AS shift FROM oba_fcu_primitive.operands(a, b)
)
SELECT CASE WHEN NOT finite THEN NULL::boolean
            WHEN am = 0 OR bm = 0 THEN FALSE
            WHEN shift <= 0 THEN FALSE
            WHEN shift >= 107 THEN TRUE
            ELSE am::numeric * oba_fcu_primitive.pow2(shift) >=
                18014398509481983::numeric * bm::numeric END
FROM p
$body$;

CREATE FUNCTION oba_fcu_primitive.overflow_addsub(
    a double precision, b double precision, subtract_b boolean
)
RETURNS boolean
LANGUAGE SQL IMMUTABLE STRICT PARALLEL SAFE
SET search_path = pg_catalog, oba_fcu_primitive
AS $body$
WITH p AS MATERIALIZED (
    SELECT *, LEAST(ae, be) AS unit_power FROM oba_fcu_primitive.operands(a, b)
), aligned AS MATERIALIZED (
    SELECT *, am::numeric * oba_fcu_primitive.pow2(ae - unit_power)
                + bm::numeric * oba_fcu_primitive.pow2(be - unit_power) AS magnitude
    FROM p
)
SELECT CASE WHEN NOT finite THEN NULL::boolean
            WHEN am = 0 OR bm = 0 THEN FALSE
            WHEN an <> (bn <> subtract_b) THEN FALSE
            WHEN GREATEST(ab, bb) < 2046 THEN FALSE
            WHEN LEAST(ab, bb) < 1993 THEN FALSE
            WHEN unit_power <= 970 THEN magnitude >=
                18014398509481983::numeric * oba_fcu_primitive.pow2(970 - unit_power)
            ELSE magnitude * 2::numeric >= 18014398509481983::numeric END
FROM aligned
$body$;
