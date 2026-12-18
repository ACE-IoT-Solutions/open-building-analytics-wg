-- One current observation at a time; no reassociated prefix-sum CUSUM formula.
CREATE TEMP TABLE vpc_chart AS
WITH RECURSIVE chart (
    source_row, upper_cusum, lower_cusum, row_reason,
    upper_alarm, lower_alarm, upper_crossing, lower_crossing
) AS (
    SELECT -1::BIGINT, 0::DOUBLE PRECISION, 0::DOUBLE PRECISION, NULL::TEXT,
           FALSE, FALSE, FALSE, FALSE
    UNION ALL
    SELECT n.source_row, v.upper_value, v.lower_value, v.reason,
           alarms.upper_now, alarms.lower_now,
           alarms.upper_now AND NOT prior.upper_alarm,
           alarms.lower_now AND NOT prior.lower_alarm
    FROM chart prior
    JOIN vpc_scored n ON n.source_row = prior.source_row + 1
    CROSS JOIN vpc_params p
    CROSS JOIN LATERAL (
        SELECT CASE WHEN n.pre_reason IS NULL AND n.forced_open IS NOT TRUE
                    THEN oba_fcu_primitive.op_add(prior.upper_cusum, n.score) END AS s_added,
               CASE WHEN n.pre_reason IS NULL AND n.forced_open IS NOT TRUE
                    THEN oba_fcu_primitive.op_add(prior.lower_cusum, n.score) END AS t_added
    ) additions
    CROSS JOIN LATERAL (
        SELECT CASE WHEN oba_fcu_primitive.finite_value(s_added)
                    THEN oba_fcu_primitive.op_sub(s_added, p.k_plus) END AS s_candidate,
               CASE WHEN oba_fcu_primitive.finite_value(t_added)
                    THEN oba_fcu_primitive.op_add(t_added, p.k_minus) END AS t_candidate
    ) candidates
    CROSS JOIN LATERAL (
        SELECT CASE WHEN n.pre_reason IS NOT NULL THEN n.pre_reason
                    WHEN n.forced_open THEN NULL
                    WHEN s_added IS NULL OR NOT oba_fcu_primitive.finite_value(s_added)
                         OR t_added IS NULL OR NOT oba_fcu_primitive.finite_value(t_added)
                         OR s_candidate IS NULL OR NOT oba_fcu_primitive.finite_value(s_candidate)
                         OR t_candidate IS NULL OR NOT oba_fcu_primitive.finite_value(t_candidate)
                    THEN 'arithmetic_unavailable' END AS reason
    ) outcome
    CROSS JOIN LATERAL (
        SELECT outcome.reason,
               CASE WHEN outcome.reason IS NULL AND n.forced_open IS NOT TRUE
                         AND s_candidate > 0 THEN s_candidate
                    ELSE 0::DOUBLE PRECISION END AS upper_value,
               CASE WHEN outcome.reason IS NULL AND n.forced_open IS NOT TRUE
                         AND t_candidate < 0 THEN t_candidate
                    ELSE 0::DOUBLE PRECISION END AS lower_value
    ) v
    CROSS JOIN LATERAL (
        SELECT v.reason IS NULL AND v.upper_value > p.h_plus AS upper_now,
               v.reason IS NULL AND v.lower_value < -p.h_minus AS lower_now
    ) alarms
)
SELECT * FROM chart WHERE source_row >= 0;

CREATE TEMP TABLE vpc_results AS
SELECT s.*, c.upper_cusum, c.lower_cusum, c.row_reason,
       c.upper_crossing, c.lower_crossing,
       CASE WHEN c.row_reason IS NULL THEN c.upper_alarm OR c.lower_alarm END AS raw,
       CASE WHEN c.row_reason IS NULL THEN c.upper_alarm OR c.lower_alarm END AS confirmed,
       CASE WHEN s.gap_before THEN 'clock_gap' END AS clock_reset,
       CASE WHEN c.row_reason IS NOT NULL THEN c.row_reason
            WHEN s.forced_open THEN 'commanded_open_reset' END AS branch_reset
FROM vpc_scored s JOIN vpc_chart c ON s.source_row = c.source_row;
