-- Commands are consumed only for ready reheat rows, never during warmup/off.
CREATE TEMP TABLE vpc_demands AS
SELECT r.*, p.channel_key,
       CASE WHEN r.occupied_state = 'ready' AND p.channel_key = 'reheat-differential'
                 AND c.command IS NULL THEN 'missing_required_input'
            WHEN r.occupied_state = 'ready' AND p.channel_key = 'reheat-differential'
                 AND (c.command < 0 OR c.command > 100) THEN 'input_ineligible'
            END AS command_reason,
       r.occupied_state = 'ready' AND p.channel_key = 'reheat-differential'
           AND c.command > 0 AND c.command <= 100 AS forced_open,
       r.occupied_state = 'ready'
           AND (p.channel_key <> 'reheat-differential' OR c.command = 0) AS needs_cells
FROM vpc_readiness r CROSS JOIN vpc_params p
LEFT JOIN vpc_command c ON r.source_row = c.source_row;
