-- Eligibility diagnostics are independent of assessment delays for Rules2/18.
CREATE TEMP TABLE apar_operands AS
SELECT c.*, c.changeover_temperature AS co, b.s, b.sp, b.m, b.r, b.o, b.h, b.c, b.d,
       b.bank_arithmetic, b.invalid_input, b.missing_input, t.transition_count
FROM apar_clocks c JOIN apar_bank_values b ON c.source_row = b.source_row
JOIN apar_transitions t ON c.source_row = t.source_row;

CREATE TEMP TABLE apar_separation AS
SELECT *,
       CASE WHEN rule_number IN (2, 18) AND occupied = 1 AND mode IS NOT NULL
                      AND r IS NOT NULL AND o IS NOT NULL
            THEN oba_fcu_primitive.op_sub(r, o) END AS r_minus_o
FROM apar_operands;

CREATE TEMP TABLE apar_eligible AS
SELECT *,
       CASE WHEN rule_number NOT IN (2, 18) THEN TRUE
            WHEN r_minus_o IS NULL THEN NULL
            WHEN NOT oba_fcu_primitive.finite_value(r_minus_o) THEN NULL
            WHEN ABS(r_minus_o) < delta_min THEN FALSE
            WHEN oba_fcu_primitive.finite_value(oba_fcu_primitive.op_sub(o, r))
                THEN oba_fcu_primitive.op_sub(o, r) <> 0
            END AS input_eligibility,
       CASE WHEN bank_arithmetic = 1 THEN TRUE
            WHEN rule_number IN (2, 18) AND r_minus_o IS NOT NULL
                      AND NOT oba_fcu_primitive.finite_value(r_minus_o) THEN TRUE
            WHEN rule_number IN (2, 18) AND r_minus_o IS NOT NULL
                      AND ABS(r_minus_o) >= delta_min
                      AND NOT oba_fcu_primitive.finite_value(oba_fcu_primitive.op_sub(o, r))
                THEN TRUE
            ELSE FALSE END AS earlier_arithmetic
FROM apar_separation;

CREATE TEMP TABLE apar_gated AS
SELECT *,
       CASE WHEN occupied IS NULL THEN 'unknown_occupancy'
            WHEN occupied = 0 THEN 'unoccupied'
            WHEN mode IS NULL THEN 'unknown_context'
            WHEN NOT supported THEN 'unsupported_operating_mode'
            WHEN earlier_arithmetic THEN 'unrepresentable_arithmetic'
            WHEN missing_input = 1 OR (rule_number IN (9, 15) AND co IS NULL)
                THEN 'missing_required_input'
            WHEN invalid_input = 1 THEN 'input_ineligible'
            WHEN occupied_elapsed < occupancy_delay THEN 'occupancy_delay'
            WHEN rule_number <> 28 AND mode_elapsed < mode_delay THEN 'mode_delay'
            WHEN rule_number = 28 AND known_elapsed < 3600 THEN 'transition_window_warmup'
            END AS gate_reason
FROM apar_eligible;

-- An ineligible fraction reaches no division, but delays retain their own precedence.
CREATE TEMP TABLE apar_ready AS
SELECT * FROM apar_gated WHERE gate_reason IS NULL AND input_eligibility IS TRUE;
