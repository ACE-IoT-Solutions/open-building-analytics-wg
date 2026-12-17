-- Predicate rows exist only after complete assessment gates and input eligibility.
CREATE TEMP TABLE apar_raw AS
SELECT g.*,
       CASE WHEN g.gate_reason IS NULL AND g.input_eligibility IS TRUE
            THEN p.predicate END AS raw,
       CASE WHEN g.gate_reason IS NOT NULL THEN g.gate_reason
            WHEN g.input_eligibility IS FALSE THEN 'input_ineligible'
            WHEN p.predicate IS NULL THEN 'unrepresentable_arithmetic' END AS reason,
       g.earlier_arithmetic OR
           (g.gate_reason IS NULL AND g.input_eligibility IS TRUE AND p.predicate IS NULL)
           AS unrepresentable_arithmetic
FROM apar_gated g LEFT JOIN apar_predicate p ON g.source_row = p.source_row;

CREATE TEMP TABLE apar_streak_groups AS
SELECT *, SUM(CASE WHEN raw IS NOT TRUE OR mode_reset = 1 THEN 1 ELSE 0 END)
    OVER (ORDER BY source_row ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
    AS streak_group
FROM apar_raw;

CREATE TEMP TABLE apar_streaks AS
SELECT *, MIN(CASE WHEN raw IS TRUE THEN unix_seconds END)
    OVER (PARTITION BY streak_group ORDER BY source_row
          ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS true_start
FROM apar_streak_groups;

CREATE TEMP TABLE apar_results AS
SELECT *,
       CASE WHEN rule_number = 28 THEN raw
            WHEN raw IS NULL THEN NULL
            WHEN raw IS FALSE THEN FALSE
            ELSE oba_fcu_primitive.op_sub(unix_seconds, true_start) >= rule_delay
            END AS confirmed,
       CASE WHEN rule_number = 28 OR raw IS NULL THEN NULL
            WHEN raw IS FALSE THEN 0::DOUBLE PRECISION
            ELSE oba_fcu_primitive.op_sub(unix_seconds, true_start)
            END AS true_elapsed
FROM apar_streaks;
