-- Credited NISTIR6994 Eq5c cold sign; target equality is inside the comfort band.
CREATE TEMP TABLE vpc_error AS
SELECT d.*,
       CASE WHEN d.state_reason IS NOT NULL THEN d.state_reason
            WHEN c.a IS NULL OR c.b IS NULL OR c.c IS NULL THEN 'missing_required_input'
            WHEN c.b > c.c THEN 'input_ineligible' END AS input_reason,
       CASE WHEN d.needs_cells AND c.a IS NOT NULL AND c.b <= c.c
            THEN CASE WHEN c.a > c.c THEN oba_fcu_primitive.op_sub(c.a, c.c)
                      WHEN c.a < c.b THEN oba_fcu_primitive.op_sub(c.a, c.b)
                      ELSE 0::DOUBLE PRECISION END END AS current_error
FROM vpc_demands d LEFT JOIN vpc_cells c ON d.source_row = c.source_row;
