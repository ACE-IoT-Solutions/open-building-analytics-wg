-- Exact timer comparison on admitted AIRCx calendar intervals, without rounding
-- integer microseconds to floating seconds. The parameter's raw signed64-bit
-- transport encoding is DATA. Both engines derive M/E here: seconds = M*2^E.
-- aircx_timer_requests(request_id, elapsed_micros BIGINT, seconds DOUBLE PRECISION,
--                      seconds_bits BIGINT) contains validated nonnegative timers.
-- Valid Gregorian0001..9999 clock differences are below2^59 microseconds.
CREATE TEMP TABLE aircx_integer_powers AS
WITH RECURSIVE powers(exponent, value) AS (
    SELECT CAST(0 AS BIGINT), CAST(1 AS DECIMAL(38, 0))
    UNION ALL
    SELECT exponent + 1, CAST(value * 2 AS DECIMAL(38, 0))
    FROM powers WHERE exponent < 112
)
SELECT * FROM powers;

CREATE TEMP TABLE aircx_timer_bits AS
SELECT request_id, elapsed_micros, seconds,
       (seconds_bits >> 52) & 2047 AS biased_exponent,
       seconds_bits & 4503599627370495 AS fraction
FROM aircx_timer_requests;

CREATE TEMP TABLE aircx_timer_parts AS
SELECT request_id, elapsed_micros, seconds,
       CAST(CASE WHEN biased_exponent = 0 THEN fraction
                 ELSE fraction + 4503599627370496 END AS DECIMAL(38, 0)) AS coefficient,
       CASE WHEN biased_exponent = 0 THEN -1074 ELSE biased_exponent - 1075 END AS exponent
FROM aircx_timer_bits;

CREATE TEMP TABLE aircx_timer_comparands AS
SELECT p.*,
       CASE WHEN p.exponent >= 0 AND p.exponent < 40
            THEN coefficient * positive.value * CAST(1000000 AS DECIMAL(38, 0))
            ELSE CAST(NULL AS DECIMAL(38, 0)) END AS integral_threshold,
       CASE WHEN p.exponent < 0 AND p.exponent > -73
                 AND CAST(elapsed_micros AS DECIMAL(38, 0)) < cutoff.value
            THEN CAST(elapsed_micros AS DECIMAL(38, 0)) * denominator.value
            ELSE CAST(NULL AS DECIMAL(38, 0)) END AS scaled_elapsed,
       cutoff.value AS elapsed_cutoff
FROM aircx_timer_parts p
JOIN aircx_integer_powers positive
    ON positive.exponent = CASE WHEN p.exponent >= 0 AND p.exponent < 40
                                THEN p.exponent ELSE 0 END
JOIN aircx_integer_powers denominator
    ON denominator.exponent = CASE WHEN p.exponent < 0 AND p.exponent > -73
                                   THEN -p.exponent ELSE 0 END
JOIN aircx_integer_powers cutoff
    ON cutoff.exponent = CASE WHEN p.exponent < 0 AND p.exponent > -73
                              THEN 73 + p.exponent ELSE 0 END;

CREATE TEMP TABLE aircx_timer_results AS
SELECT request_id,
       CASE
       WHEN coefficient = 0 THEN CASE WHEN elapsed_micros = 0 THEN 0 ELSE 1 END
       WHEN elapsed_micros = 0 THEN -1
       -- Even M=1/E=40 exceeds the entire admitted Gregorian clock span.
       WHEN exponent >= 40 THEN -1
       -- M<2^53 makes every positive integer microsecond strictly greater here.
       WHEN exponent <= -73 THEN 1
       WHEN exponent >= 0 THEN
            CASE WHEN CAST(elapsed_micros AS DECIMAL(38, 0)) < integral_threshold THEN -1
                 WHEN CAST(elapsed_micros AS DECIMAL(38, 0)) = integral_threshold THEN 0
                 ELSE 1 END
       WHEN CAST(elapsed_micros AS DECIMAL(38, 0)) >= elapsed_cutoff THEN 1
       ELSE CASE WHEN scaled_elapsed < coefficient * CAST(1000000 AS DECIMAL(38, 0)) THEN -1
                 WHEN scaled_elapsed = coefficient * CAST(1000000 AS DECIMAL(38, 0)) THEN 0
                 ELSE 1 END
       END AS comparison
FROM aircx_timer_comparands;
