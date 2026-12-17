-- Numeric diagnostic destinations are separate from the public Boolean series.
CREATE TEMP TABLE apar_diagnostics AS
SELECT source_row, unix_seconds,
       CAST(mode AS DOUBLE PRECISION) AS mode,
       CAST(occupied AS DOUBLE PRECISION) AS occupied,
       occupied_elapsed, mode_elapsed, known_elapsed, true_elapsed,
       CASE WHEN rule_number = 28 THEN CAST(transition_count AS DOUBLE PRECISION)
            END AS transition_count,
       CASE WHEN input_eligibility IS TRUE THEN 1::DOUBLE PRECISION
            WHEN input_eligibility IS FALSE THEN 0::DOUBLE PRECISION END AS input_eligibility,
       CASE WHEN occupied = 1 AND mode IS NOT NULL THEN current_h END AS normalized_h,
       CASE WHEN occupied = 1 AND mode IS NOT NULL THEN current_c END AS normalized_c,
       CASE WHEN occupied = 1 AND mode IS NOT NULL THEN current_d END AS normalized_d,
       CASE WHEN unrepresentable_arithmetic THEN 1::DOUBLE PRECISION
            ELSE 0::DOUBLE PRECISION END AS unrepresentable_arithmetic
FROM apar_results;
