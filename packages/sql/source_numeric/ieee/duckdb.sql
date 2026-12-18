-- Private source prototype. Same finite-input operation names, engine-native operators.
CREATE SCHEMA oba_fcu_primitive;

CREATE MACRO oba_fcu_primitive.finite_value(x) AS isfinite(CAST(x AS DOUBLE));

CREATE MACRO oba_fcu_primitive.signed_zero(negative) AS
    CASE WHEN negative THEN CAST('-0' AS DOUBLE) ELSE CAST('0' AS DOUBLE) END;

CREATE MACRO oba_fcu_primitive.signed_infinity(negative) AS
    CASE WHEN negative THEN CAST('-Infinity' AS DOUBLE) ELSE CAST('Infinity' AS DOUBLE) END;

CREATE MACRO oba_fcu_primitive.op_add(a, b) AS
    CASE WHEN isfinite(CAST(a AS DOUBLE)) AND isfinite(CAST(b AS DOUBLE))
         THEN CAST(a AS DOUBLE) + CAST(b AS DOUBLE) ELSE NULL::DOUBLE END;

CREATE MACRO oba_fcu_primitive.op_sub(a, b) AS
    CASE WHEN isfinite(CAST(a AS DOUBLE)) AND isfinite(CAST(b AS DOUBLE))
         THEN CAST(a AS DOUBLE) - CAST(b AS DOUBLE) ELSE NULL::DOUBLE END;

CREATE MACRO oba_fcu_primitive.op_mul(a, b) AS
    CASE WHEN isfinite(CAST(a AS DOUBLE)) AND isfinite(CAST(b AS DOUBLE))
         THEN CAST(a AS DOUBLE) * CAST(b AS DOUBLE) ELSE NULL::DOUBLE END;

CREATE MACRO oba_fcu_primitive.op_div(a, b) AS
    CASE WHEN isfinite(CAST(a AS DOUBLE)) AND isfinite(CAST(b AS DOUBLE))
         THEN CAST(a AS DOUBLE) / CAST(b AS DOUBLE) ELSE NULL::DOUBLE END;
