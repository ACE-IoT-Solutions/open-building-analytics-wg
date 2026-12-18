-- Resolved value arguments only; no single-evaluation claim for volatile calls.
-- Branch bounds keep every selected exact integer crossproduct below2^112.
CREATE SCHEMA IF NOT EXISTS aircx_primitive;
CREATE OR REPLACE MACRO aircx_primitive.timer_compare(
    elapsed, coefficient, exponent_value, integral_threshold, denominator, elapsed_cutoff
) AS (
    CASE WHEN elapsed IS NULL THEN CAST(NULL AS INTEGER)
         WHEN coefficient = 0 THEN CASE WHEN elapsed = 0 THEN 0 ELSE 1 END
         WHEN elapsed = 0 THEN -1
         WHEN exponent_value >= 40 THEN -1
         WHEN exponent_value <= -73 THEN 1
         WHEN exponent_value >= 0 THEN
             CASE WHEN CAST(elapsed AS DECIMAL(38, 0)) < integral_threshold THEN -1
                  WHEN CAST(elapsed AS DECIMAL(38, 0)) = integral_threshold THEN 0 ELSE 1 END
         WHEN CAST(elapsed AS DECIMAL(38, 0)) >= elapsed_cutoff THEN 1
         ELSE CASE WHEN CAST(elapsed AS DECIMAL(38, 0)) * denominator
                            < coefficient * CAST(1000000 AS DECIMAL(38, 0)) THEN -1
                   WHEN CAST(elapsed AS DECIMAL(38, 0)) * denominator
                            = coefficient * CAST(1000000 AS DECIMAL(38, 0)) THEN 0
                   ELSE 1 END
    END
);
