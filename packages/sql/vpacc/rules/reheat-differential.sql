-- A valid positive command forces zero; its temperature cells remain unread.
CREATE TEMP TABLE vpc_error AS
SELECT d.*,
       CASE WHEN d.state_reason IS NOT NULL THEN d.state_reason
            WHEN d.command_reason IS NOT NULL THEN d.command_reason
            WHEN d.forced_open THEN NULL
            WHEN c.a IS NULL OR c.b IS NULL THEN 'missing_required_input' END AS input_reason,
       CASE WHEN d.forced_open THEN 0::DOUBLE PRECISION
            WHEN d.needs_cells AND c.a IS NOT NULL AND c.b IS NOT NULL
            THEN oba_fcu_primitive.op_sub(c.a, c.b) END AS current_error
FROM vpc_demands d LEFT JOIN vpc_cells c ON d.source_row = c.source_row;
