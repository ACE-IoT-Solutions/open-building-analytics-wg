-- Exact nonzero round-to-zero predicates. Source proof: IEEE-UNDERFLOW-DESIGN.md.
CREATE FUNCTION oba_fcu_primitive.underflow_mul(a double precision, b double precision)
RETURNS boolean
LANGUAGE SQL IMMUTABLE STRICT PARALLEL SAFE
SET search_path = pg_catalog, oba_fcu_primitive
AS $body$
WITH p AS MATERIALIZED (
    SELECT *, -1075 - ae - be AS k FROM oba_fcu_primitive.operands(a, b)
)
SELECT CASE WHEN NOT finite THEN NULL::boolean
            WHEN am = 0 OR bm = 0 THEN FALSE
            WHEN k < 0 THEN FALSE
            WHEN k >= 106 THEN TRUE
            ELSE am::numeric * bm::numeric <= oba_fcu_primitive.pow2(k) END
FROM p
$body$;

CREATE FUNCTION oba_fcu_primitive.underflow_div(a double precision, b double precision)
RETURNS boolean
LANGUAGE SQL IMMUTABLE STRICT PARALLEL SAFE
SET search_path = pg_catalog, oba_fcu_primitive
AS $body$
WITH p AS MATERIALIZED (
    SELECT *, ae - be + 1075 AS shift FROM oba_fcu_primitive.operands(a, b)
)
SELECT CASE WHEN NOT finite THEN NULL::boolean
            WHEN am = 0 OR bm = 0 THEN FALSE
            WHEN shift >= 53 THEN FALSE
            WHEN shift <= -53 THEN TRUE
            WHEN shift >= 0 THEN
                am::numeric * oba_fcu_primitive.pow2(shift) <= bm::numeric
            ELSE am::numeric <= bm::numeric * oba_fcu_primitive.pow2(-shift) END
FROM p
$body$;
