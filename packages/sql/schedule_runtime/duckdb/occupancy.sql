-- Own the governing C-locale scalar PREDICATE projection, not an approximate TRY_CAST.
-- NULL input remains NULL. Nonnull invalid/NaN/positive-Infinity text gives false;
-- these still remain known occupancy cells in the source's assessment denominator.
CREATE OR REPLACE MACRO sr_ascii_lower(text_value) AS (
    translate(text_value, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz')
);
CREATE OR REPLACE MACRO sr_float_token(text_value) AS (
    sr_ascii_lower(trim(text_value, chr(9) || chr(10) || chr(11) || chr(12) || chr(13) || ' '))
);
CREATE OR REPLACE MACRO sr_exponent_parts(mantissa, exponent_text, radix_width) AS (
    WITH spelling AS (
        SELECT starts_with(exponent_text, '-') AS negative,
               coalesce(nullif(ltrim(CASE WHEN starts_with(exponent_text, '-') OR
                                               starts_with(exponent_text, '+')
                                         THEN substr(exponent_text, 2) ELSE exponent_text END, '0'), ''), '0') AS digits,
               CAST(radix_width * length(mantissa) + 2000 AS VARCHAR) AS bound
    ), classified AS (
        SELECT *, length(digits) > length(bound) OR
                  (length(digits) = length(bound) AND digits > bound) AS dominates
        FROM spelling
    )
    SELECT struct_pack(
        dominates := dominates,
        value := CASE WHEN dominates THEN CAST(0 AS BIGINT)
                      ELSE CAST(digits AS BIGINT) * CASE WHEN negative THEN -1 ELSE 1 END END
    ) FROM classified
);

CREATE OR REPLACE MACRO sr_hex_parts(absolute_token) AS (
    WITH token AS (
        SELECT split_part(substr(absolute_token, 3), 'p', 1) AS mantissa,
               CASE WHEN strpos(absolute_token, 'p') = 0 THEN '0'
                    ELSE split_part(absolute_token, 'p', 2) END AS exponent_text
    ), digits AS (
        SELECT *, coalesce(nullif(ltrim(replace(mantissa, '.', ''), '0'), ''), '0') AS significant,
               CASE WHEN strpos(mantissa, '.') = 0 THEN 0
                    ELSE length(split_part(mantissa, '.', 2)) END AS fraction_digits,
               sr_exponent_parts(mantissa, exponent_text, 4) AS exponent
        FROM token
    ), prefix AS (
        SELECT *, substr(significant, 1, 16) AS prefix_digits,
               regexp_matches(substr(significant, 17), '[1-9a-f]') AS tail_nonzero
        FROM digits
    ), bits AS (
        SELECT *, (SELECT string_agg(
            CASE substr(prefix_digits, position, 1)
                WHEN '0' THEN '0000' WHEN '1' THEN '0001' WHEN '2' THEN '0010' WHEN '3' THEN '0011'
                WHEN '4' THEN '0100' WHEN '5' THEN '0101' WHEN '6' THEN '0110' WHEN '7' THEN '0111'
                WHEN '8' THEN '1000' WHEN '9' THEN '1001' WHEN 'a' THEN '1010' WHEN 'b' THEN '1011'
                WHEN 'c' THEN '1100' WHEN 'd' THEN '1101' WHEN 'e' THEN '1110' WHEN 'f' THEN '1111' END,
            '' ORDER BY position
        ) FROM range(1, length(prefix_digits) + 1) AS hex_digits(position)) AS prefix_bits
        FROM prefix
    )
    SELECT struct_pack(
        zero := significant = '0', dominates := exponent.dominates,
        binary_position := 4 * (length(significant) - 1) +
            CASE substr(significant, 1, 1) WHEN '1' THEN 1 WHEN '2' THEN 2 WHEN '3' THEN 2
                 WHEN '4' THEN 3 WHEN '5' THEN 3 WHEN '6' THEN 3 WHEN '7' THEN 3 ELSE 4 END
            + exponent.value - 4 * fraction_digits,
        prefix := rpad(ltrim(prefix_bits, '0'), 64, '0'), tail_nonzero := tail_nonzero
    ) FROM bits
);
CREATE OR REPLACE MACRO sr_hex_compare(parsed, boundary_significand, boundary_exponent) AS (
    CASE WHEN parsed.zero THEN -1
         WHEN parsed.binary_position < length(boundary_significand) + boundary_exponent THEN -1
         WHEN parsed.binary_position > length(boundary_significand) + boundary_exponent THEN 1
         WHEN parsed.prefix < rpad(boundary_significand, 64, '0') THEN -1
         WHEN parsed.prefix > rpad(boundary_significand, 64, '0') THEN 1
         WHEN parsed.tail_nonzero THEN 1 ELSE 0 END
);

CREATE OR REPLACE MACRO sr_occupancy_numeric(text_value) AS (
    WITH token AS (
        SELECT sr_float_token(text_value) AS token
    ), magnitude AS (
        SELECT *, starts_with(token, '-') AS negative,
               CASE WHEN starts_with(token, '-') OR starts_with(token, '+')
                    THEN substr(token, 2) ELSE token END AS absolute
        FROM token
    ), grammar AS (
        SELECT *, regexp_full_match(absolute, '(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:e[+-]?[0-9]+)?') AS decimal_valid,
               regexp_full_match(absolute, '0x(?:[0-9a-f]+(?:\.[0-9a-f]*)?|\.[0-9a-f]+)(?:p[+-]?[0-9]+)?') AS hex_valid
        FROM magnitude
    ), safe_inputs AS (
        SELECT *, CASE WHEN decimal_valid THEN split_part(absolute, 'e', 1) ELSE '0' END AS decimal_mantissa,
               sr_exponent_parts(CASE WHEN decimal_valid THEN split_part(absolute, 'e', 1) ELSE '0' END,
                   CASE WHEN decimal_valid AND strpos(absolute, 'e') > 0
                        THEN split_part(absolute, 'e', 2) ELSE '0' END, 1) AS decimal_exponent,
               sr_hex_parts(CASE WHEN hex_valid THEN absolute ELSE '0x0' END) AS hex_value
        FROM grammar
    ), decoded AS (
        SELECT *, NOT regexp_matches(decimal_mantissa, '[1-9]') AS decimal_zero,
               CASE WHEN decimal_valid AND NOT decimal_exponent.dominates
                    THEN decimal_mantissa || 'e' || CAST(decimal_exponent.value AS VARCHAR)
                    ELSE '0' END AS decimal_literal
        FROM safe_inputs
    ), comparisons AS (
        SELECT *,
               CASE WHEN hex_valid THEN sr_hex_compare(hex_value, b.low_bits, b.low_exp)
                    ELSE sr_decimal_compare(decimal_literal, b.low_text) END AS against_low,
               CASE WHEN hex_valid THEN sr_hex_compare(hex_value, b.high_bits, b.high_exp)
                    ELSE sr_decimal_compare(decimal_literal, b.high_text) END AS against_high,
               CASE WHEN hex_valid THEN sr_hex_compare(hex_value, b.upper_bits, b.upper_exp)
                    ELSE sr_decimal_compare(decimal_literal, b.upper_text) END AS against_upper
        FROM decoded CROSS JOIN sr_occupancy_boundaries b
    )
    SELECT CASE WHEN text_value IS NULL THEN NULL
                WHEN token IN ('-inf', '-infinity') THEN true
                WHEN NOT decimal_valid AND NOT hex_valid THEN false
                WHEN (decimal_valid AND decimal_zero) OR (hex_valid AND hex_value.zero) THEN true
                WHEN (decimal_valid AND decimal_exponent.dominates) OR
                     (hex_valid AND hex_value.dominates) THEN false
                WHEN against_low <= 0 THEN false
                WHEN negative THEN against_high < 0
                ELSE against_upper <= 0 END
    FROM comparisons
);
CREATE OR REPLACE MACRO sr_unoccupied(text_value) AS (
    CASE WHEN text_value IS NULL THEN NULL ELSE
        sr_ascii_lower(trim(text_value, ' ')) IN
            ('unoccupied', 'unocc', 'off', 'false', 'night', 'standby', 'setback', 'no')
        OR sr_occupancy_numeric(text_value) END
);
