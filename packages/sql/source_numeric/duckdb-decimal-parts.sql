-- Owned decimal transport helpers. Inputs are validated renderer ASCII literals.
-- No scientific operation is performed through DOUBLE until an explicit projection.
CREATE OR REPLACE MACRO sn_decimal_parts(literal_text) AS (
    WITH spelling AS (
        SELECT lower(CAST(literal_text AS VARCHAR)) AS text
    ), signed AS (
        SELECT starts_with(text, '-') AS negative,
               CASE WHEN starts_with(text, '-') OR starts_with(text, '+')
                    THEN substr(text, 2) ELSE text END AS magnitude
        FROM spelling
    ), exponent AS (
        SELECT negative, split_part(magnitude, 'e', 1) AS mantissa,
               CASE WHEN strpos(magnitude, 'e') = 0 THEN 0
                    ELSE CAST(split_part(magnitude, 'e', 2) AS INTEGER) END AS power
        FROM signed
    ), digits AS (
        SELECT negative,
               coalesce(nullif(ltrim(replace(mantissa, '.', ''), '0'), ''), '0') AS coefficient,
               CASE WHEN strpos(mantissa, '.') = 0 THEN 0
                    ELSE length(split_part(mantissa, '.', 2)) END - power AS dscale
        FROM exponent
    )
    SELECT CASE WHEN literal_text IS NULL THEN NULL ELSE struct_pack(
        coefficient := CASE WHEN dscale < 0 THEN coefficient || repeat('0', -dscale)
                            ELSE coefficient END,
        dscale := CAST(greatest(dscale, 0) AS INTEGER),
        negative := negative AND coefficient <> '0'
    ) END FROM digits
);

CREATE OR REPLACE MACRO sn_decimal_text(coefficient_digits, decimal_scale, negative_value) AS (
    WITH value AS (
        SELECT coalesce(nullif(ltrim(CAST(coefficient_digits AS VARCHAR), '0'), ''), '0') AS digits,
               CAST(decimal_scale AS INTEGER) AS dscale
    ), padded AS (
        SELECT digits, dscale,
               lpad(digits, CAST(greatest(length(digits), dscale + 1) AS INTEGER), '0') AS text
        FROM value
    )
    SELECT CASE WHEN coefficient_digits IS NULL OR decimal_scale IS NULL OR negative_value IS NULL
                THEN NULL ELSE CASE WHEN negative_value AND digits <> '0' THEN '-' ELSE '' END ||
           CASE WHEN dscale = 0 THEN text
                ELSE substr(text, 1, length(text) - dscale) || '.' ||
                     substr(text, length(text) - dscale + 1) END
    END FROM padded
);

CREATE OR REPLACE MACRO sn_decimal_compare(left_text, right_text) AS (
    WITH input_args AS (
        SELECT sn_decimal_parts(left_text) AS lhs, sn_decimal_parts(right_text) AS rhs
    ), magnitude AS (
        SELECT lhs, rhs,
               length(lhs.coefficient) - lhs.dscale AS left_position,
               length(rhs.coefficient) - rhs.dscale AS right_position,
               greatest(length(lhs.coefficient), length(rhs.coefficient)) AS width
        FROM input_args
    ), ordered AS (
        SELECT lhs, rhs,
               CASE WHEN lhs.coefficient = '0' AND rhs.coefficient = '0' THEN 0
                    WHEN lhs.coefficient = '0' THEN -1
                    WHEN rhs.coefficient = '0' THEN 1
                    WHEN left_position < right_position THEN -1
                    WHEN left_position > right_position THEN 1
                    WHEN rpad(lhs.coefficient, CAST(width AS INTEGER), '0') <
                         rpad(rhs.coefficient, CAST(width AS INTEGER), '0') THEN -1
                    WHEN rpad(lhs.coefficient, CAST(width AS INTEGER), '0') >
                         rpad(rhs.coefficient, CAST(width AS INTEGER), '0') THEN 1
                    ELSE 0 END AS comparison
        FROM magnitude
    )
    SELECT CASE WHEN left_text IS NULL OR right_text IS NULL THEN NULL
                WHEN lhs.negative <> rhs.negative THEN CASE WHEN lhs.negative THEN -1 ELSE 1 END
                WHEN lhs.negative THEN -comparison ELSE comparison END
    FROM ordered
);
