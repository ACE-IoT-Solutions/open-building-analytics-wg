-- Source-only. Install AFTER the immutable six qualified IEEE primitive resources.
-- Caller supplies resolved operands and an explicit reached flag. Never use this to
-- evaluate an unselected CASE branch. NULL inputs are absence, not range failures.
CREATE SCHEMA oba_source_numeric;
CREATE FUNCTION oba_source_numeric.selected(
    operation text, a double precision, b double precision,
    reached boolean, reject_rounded_zero boolean
) RETURNS TABLE(value double precision, range_error boolean)
LANGUAGE SQL IMMUTABLE PARALLEL SAFE
SET search_path = pg_catalog, oba_fcu_primitive
AS $body$
WITH calculated AS MATERIALIZED (
    SELECT CASE WHEN NOT reached OR a IS NULL OR b IS NULL THEN NULL::double precision
                WHEN operation = 'add' THEN oba_fcu_primitive.op_add(a, b)
                WHEN operation = 'sub' THEN oba_fcu_primitive.op_sub(a, b)
                WHEN operation = 'mul' THEN oba_fcu_primitive.op_mul(a, b)
                WHEN operation = 'div' THEN oba_fcu_primitive.op_div(a, b)
                ELSE NULL::double precision END AS v
)
SELECT v, CASE WHEN NOT reached OR a IS NULL OR b IS NULL THEN FALSE
              WHEN v IS NULL OR NOT oba_fcu_primitive.finite_value(v) THEN TRUE
              WHEN reject_rounded_zero AND v = 0 AND a <> 0
                   AND (operation = 'div' OR (operation = 'mul' AND b <> 0)) THEN TRUE
              ELSE FALSE END
FROM calculated
$body$;
