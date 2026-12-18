-- Every declared duration has source_unit='s': source-wire bits are the original
-- typed override or the literal nominal default, with no unit arithmetic rewrite.
CREATE TEMP TABLE aircx_timer_parameter_bits AS
SELECT name,
       CASE WHEN explicit_override THEN override_bits ELSE nominal_bits END AS bits
FROM aircx_parameter_wire
WHERE source_unit = 's';

CREATE TEMP TABLE aircx_timer_parameter_parts AS
SELECT name,
       CAST(CASE WHEN ((bits >> 52) & 2047) = 0 THEN bits & 4503599627370495
                 ELSE (bits & 4503599627370495) + 4503599627370496 END
                 AS DECIMAL(38, 0)) AS coefficient,
       CASE WHEN ((bits >> 52) & 2047) = 0 THEN -1074
            ELSE ((bits >> 52) & 2047) - 1075 END AS exponent_value
FROM aircx_timer_parameter_bits;

CREATE TEMP TABLE aircx_timer_parameters AS
SELECT p.name, p.coefficient, p.exponent_value,
       CASE WHEN p.exponent_value >= 0 AND p.exponent_value < 40
            THEN p.coefficient * positive.value * CAST(1000000 AS DECIMAL(38, 0))
            ELSE CAST(0 AS DECIMAL(38, 0)) END AS integral_threshold,
       denominator.value AS denominator, cutoff.value AS elapsed_cutoff
FROM aircx_timer_parameter_parts p
JOIN aircx_integer_powers positive
    ON positive.exponent = CASE WHEN p.exponent_value >= 0 AND p.exponent_value < 40
                                THEN p.exponent_value ELSE 0 END
JOIN aircx_integer_powers denominator
    ON denominator.exponent = CASE WHEN p.exponent_value < 0 AND p.exponent_value > -73
                                   THEN -p.exponent_value ELSE 0 END
JOIN aircx_integer_powers cutoff
    ON cutoff.exponent = CASE WHEN p.exponent_value < 0 AND p.exponent_value > -73
                              THEN 73 + p.exponent_value ELSE 0 END;
