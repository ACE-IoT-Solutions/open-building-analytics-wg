-- Exact source NUMERIC 100.0*p - 1e-9, then the source's one float8 coercion.
-- The validated renderer coefficient has at most 17 significant digits; scale can reach324.
CREATE OR REPLACE MACRO sr_motor_threshold_text(parameter_literal) AS (
    WITH RECURSIVE parameter AS (
        SELECT sr_decimal_parts(parameter_literal) AS value
    ), scale AS (
        SELECT value, greatest(value.dscale + 1, 9) AS dscale FROM parameter
    ), aligned AS (
        SELECT dscale,
               coalesce(nullif(ltrim(
                   value.coefficient || '000' || repeat('0', dscale - value.dscale - 1), '0'
               ), ''), '0') AS left_digits,
               '1' || repeat('0', dscale - 9) AS right_digits
        FROM scale
    ), order_value AS (
        SELECT *, length(left_digits) < length(right_digits) OR
                  (length(left_digits) = length(right_digits) AND left_digits < right_digits)
                  AS negative,
               greatest(length(left_digits), length(right_digits)) AS width
        FROM aligned
    ), operands AS MATERIALIZED (
        SELECT dscale, negative, width,
               lpad(CASE WHEN negative THEN right_digits ELSE left_digits END,
                    CAST(width AS INTEGER), '0') AS larger,
               lpad(CASE WHEN negative THEN left_digits ELSE right_digits END,
                    CAST(width AS INTEGER), '0') AS smaller
        FROM order_value
    ), subtraction(position, borrow, digits) AS (
        SELECT CAST(0 AS INTEGER), CAST(0 AS INTEGER), CAST('' AS VARCHAR)
        UNION ALL
        SELECT position + 1,
               CASE WHEN CAST(substr(larger, width - position, 1) AS INTEGER) -
                              CAST(substr(smaller, width - position, 1) AS INTEGER) - borrow < 0
                    THEN 1 ELSE 0 END,
               CAST((CAST(substr(larger, width - position, 1) AS INTEGER) -
                     CAST(substr(smaller, width - position, 1) AS INTEGER) - borrow + 10) % 10
                    AS VARCHAR) || digits
        FROM subtraction CROSS JOIN operands
        WHERE position < width
    )
    SELECT CASE WHEN parameter_literal IS NULL THEN NULL
                WHEN borrow <> 0 THEN error('Internal decimal subtraction borrow')
                ELSE sr_decimal_text(digits, dscale, negative) END
    FROM subtraction CROSS JOIN operands WHERE position = width
);
CREATE OR REPLACE MACRO sr_motor_threshold(parameter_literal) AS (
    CAST(sr_motor_threshold_text(parameter_literal) AS DOUBLE)
);
