-- Finite facts survive a later failed operation; commanded-open never normalizes zero.
CREATE TEMP TABLE vpc_centered AS
SELECT e.*,
       CASE WHEN oba_fcu_primitive.finite_value(current_error)
            THEN current_error END AS error_value,
       CASE WHEN input_reason IS NULL AND forced_open IS NOT TRUE
                 AND oba_fcu_primitive.finite_value(current_error)
            THEN oba_fcu_primitive.op_sub(current_error, p.mu) END AS centered
FROM vpc_error e CROSS JOIN vpc_params p;

CREATE TEMP TABLE vpc_quotients AS
SELECT c.*,
       CASE WHEN oba_fcu_primitive.finite_value(centered)
            THEN oba_fcu_primitive.op_div(centered, p.sigma) END AS quotient
FROM vpc_centered c CROSS JOIN vpc_params p;

CREATE TEMP TABLE vpc_scored AS
SELECT *,
       CASE WHEN oba_fcu_primitive.finite_value(quotient) THEN quotient END AS score,
       CASE WHEN input_reason IS NOT NULL THEN input_reason
            WHEN forced_open THEN NULL
            WHEN current_error IS NULL OR NOT oba_fcu_primitive.finite_value(current_error)
                 OR centered IS NULL OR NOT oba_fcu_primitive.finite_value(centered)
                 OR quotient IS NULL OR NOT oba_fcu_primitive.finite_value(quotient)
            THEN 'arithmetic_unavailable' END AS pre_reason
FROM vpc_quotients;
