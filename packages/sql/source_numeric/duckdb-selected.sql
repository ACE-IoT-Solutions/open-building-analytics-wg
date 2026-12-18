-- Same resolved-operand contract as postgres-selected.sql; no volatile macro operands.
CREATE SCHEMA oba_source_numeric;
CREATE MACRO oba_source_numeric.selected(operation, a, b, reached, reject_rounded_zero) AS TABLE (
    WITH calculated AS MATERIALIZED (
        SELECT CASE WHEN NOT reached OR a IS NULL OR b IS NULL THEN NULL::DOUBLE
                    WHEN operation = 'add' THEN oba_fcu_primitive.op_add(a, b)
                    WHEN operation = 'sub' THEN oba_fcu_primitive.op_sub(a, b)
                    WHEN operation = 'mul' THEN oba_fcu_primitive.op_mul(a, b)
                    WHEN operation = 'div' THEN oba_fcu_primitive.op_div(a, b)
                    ELSE NULL::DOUBLE END AS v
    )
    SELECT v AS value,
           CASE WHEN NOT reached OR a IS NULL OR b IS NULL THEN FALSE
                WHEN v IS NULL OR NOT oba_fcu_primitive.finite_value(v) THEN TRUE
                WHEN reject_rounded_zero AND v = 0 AND a <> 0
                     AND (operation = 'div' OR (operation = 'mul' AND b <> 0)) THEN TRUE
                ELSE FALSE END AS range_error
    FROM calculated
);
