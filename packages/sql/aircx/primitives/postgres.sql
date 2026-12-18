-- Native exact-rational duration comparison, with predecoded nonnegative finite
-- binary64 parameter factors. Elapsed intervals obey admitted Gregorian bounds.
CREATE SCHEMA IF NOT EXISTS aircx_primitive;
CREATE OR REPLACE FUNCTION aircx_primitive.timer_compare(
    elapsed BIGINT, coefficient NUMERIC, exponent_value BIGINT,
    integral_threshold NUMERIC, denominator NUMERIC, elapsed_cutoff NUMERIC
) RETURNS INTEGER LANGUAGE SQL IMMUTABLE STRICT PARALLEL SAFE AS $timer$
SELECT CASE
    WHEN coefficient = 0 THEN CASE WHEN elapsed = 0 THEN 0 ELSE 1 END
    WHEN elapsed = 0 THEN -1
    WHEN exponent_value >= 40 THEN -1
    WHEN exponent_value <= -73 THEN 1
    WHEN exponent_value >= 0 THEN
        CASE WHEN CAST(elapsed AS NUMERIC) < integral_threshold THEN -1
             WHEN CAST(elapsed AS NUMERIC) = integral_threshold THEN 0 ELSE 1 END
    WHEN CAST(elapsed AS NUMERIC) >= elapsed_cutoff THEN 1
    ELSE CASE WHEN CAST(elapsed AS NUMERIC) * denominator < coefficient * 1000000 THEN -1
              WHEN CAST(elapsed AS NUMERIC) * denominator = coefficient * 1000000 THEN 0
              ELSE 1 END
END
$timer$;
