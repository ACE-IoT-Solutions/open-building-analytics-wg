-- Source-only bounded division lane: nonnegative elapsed coefficients and RESET slope.
-- Inputs must satisfy NUMERIC-DOMAIN.md; not a general PostgreSQL NUMERIC API.
CREATE OR REPLACE MACRO sn_integer_power10(exponent_value) AS (
    CAST('1' || repeat('0', CAST(exponent_value AS INTEGER)) AS HUGEINT)
);
CREATE OR REPLACE MACRO sn_floor_quarter(integer_value) AS (
    CASE WHEN integer_value >= 0 THEN integer_value // 4
         ELSE -((-integer_value + 3) // 4) END
);
CREATE OR REPLACE MACRO sn_numeric_leading(coefficient_value, scale_value) AS (
    WITH value AS (
        SELECT CAST(coefficient_value AS HUGEINT) AS coefficient,
               CAST(scale_value AS INTEGER) AS dscale
    ), weight AS (
        SELECT coefficient, dscale,
               CASE WHEN coefficient = 0 THEN 0
                    ELSE sn_floor_quarter(length(CAST(coefficient AS VARCHAR)) - dscale - 1)
               END AS base_weight
        FROM value
    )
    SELECT struct_pack(
        base_weight := base_weight,
        first_digit := CASE WHEN coefficient = 0 THEN CAST(0 AS HUGEINT)
                            WHEN dscale + 4 * base_weight >= 0
                            THEN coefficient // sn_integer_power10(dscale + 4 * base_weight)
                            ELSE coefficient * sn_integer_power10(-dscale - 4 * base_weight) END
    ) FROM weight
);
CREATE OR REPLACE MACRO sn_numeric_divide_text(n_coefficient, n_scale, d_coefficient, d_scale) AS (
    WITH RECURSIVE input_args AS (
        SELECT CAST(n_coefficient AS HUGEINT) AS nc, CAST(n_scale AS INTEGER) AS ns,
               CAST(d_coefficient AS HUGEINT) AS dc, CAST(d_scale AS INTEGER) AS ds
    ), operand_leading AS (
        SELECT *, sn_numeric_leading(nc, ns) AS nl,
                  sn_numeric_leading(CASE WHEN dc = 0 THEN 1 ELSE dc END, ds) AS dl
        FROM input_args
    ), quotient_scale AS (
        SELECT *, CAST(least(1000, greatest(
            16 - 4 * (nl.base_weight - dl.base_weight -
                      CASE WHEN nl.first_digit <= dl.first_digit THEN 1 ELSE 0 END),
            ns, ds, 0
        )) AS INTEGER) AS qs
        FROM operand_leading
    ), operands AS MATERIALIZED (
        SELECT nc, dc, qs,
               CAST(nc AS VARCHAR) || repeat('0', ds + qs) AS numerator_digits,
               (CASE WHEN dc = 0 THEN 1 ELSE dc END) * sn_integer_power10(ns) AS denominator
        FROM quotient_scale
    ), division(position, remainder_value, quotient_digits) AS (
        SELECT CAST(0 AS INTEGER), CAST(0 AS HUGEINT), CAST('' AS VARCHAR)
        UNION ALL
        SELECT position + 1,
               (remainder_value * 10 + CAST(substr(numerator_digits, position + 1, 1) AS HUGEINT))
                   % denominator,
               quotient_digits || CAST(
                   (remainder_value * 10 + CAST(substr(numerator_digits, position + 1, 1) AS HUGEINT))
                       // denominator AS VARCHAR
               )
        FROM division CROSS JOIN operands
        WHERE position < length(numerator_digits)
    ), last_digit AS (
        SELECT dc, qs, denominator, remainder_value,
               CAST(coalesce(nullif(ltrim(quotient_digits, '0'), ''), '0') AS HUGEINT) AS quotient
        FROM division CROSS JOIN operands
        WHERE position = length(numerator_digits)
    )
    SELECT CASE WHEN dc = 0 THEN NULL ELSE sn_decimal_text(
        CAST(quotient + CASE WHEN 2 * remainder_value >= denominator THEN 1 ELSE 0 END AS VARCHAR),
        qs, false
    ) END FROM last_digit
);
