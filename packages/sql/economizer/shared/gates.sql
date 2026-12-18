-- Single bound equipment. ROWS startup, not elapsed-time startup: long gaps do not reset it.
CREATE TEMP TABLE ec_fan AS
SELECT h.*, CASE WHEN supply_fan_operating_status IS NOT NULL
                 THEN CASE WHEN supply_fan_operating_status > p.fan_on_min THEN 1 ELSE 0 END
                 WHEN supply_fan_command IS NOT NULL
                 THEN CASE WHEN supply_fan_command > p.fan_on_min THEN 1 ELSE 0 END
                 ELSE NULL END AS fan_on,
       row_number() OVER (ORDER BY tick) AS position
FROM ec_filled h CROSS JOIN ec_parameters p;
CREATE TEMP TABLE ec_startup AS
WITH last_off AS (
    SELECT *, max(CASE WHEN coalesce(fan_on, 0) = 0 THEN position ELSE 0 END)
        OVER (ORDER BY tick ROWS UNBOUNDED PRECEDING) AS off_position
    FROM ec_fan
)
SELECT *, position - off_position AS consecutive_fan_on FROM last_off;
CREATE TEMP TABLE ec_ready AS
SELECT h.*,
       CASE WHEN p.rule_number <> 2 AND fan_on IS NULL THEN 0
            WHEN p.require_run_proof < 0.5 THEN 1
            WHEN operating_status > 0.05 THEN 1 ELSE 0 END AS proof_active,
       CASE WHEN p.require_run_proof >= 0.5 AND coalesce(operating_status, 0) <= 0.05 THEN FALSE
            WHEN p.rule_number = 2 THEN TRUE
            WHEN coalesce(fan_on, 0) = 0 THEN FALSE
            WHEN consecutive_fan_on < p.startup_rows THEN FALSE ELSE TRUE END AS assessed
FROM ec_startup h CROSS JOIN ec_parameters p;
CREATE TEMP TABLE ec_suppression AS
SELECT CASE WHEN p.require_run_proof >= 0.5 AND count(h.operating_status) = 0 THEN TRUE
            WHEN p.rule_number <> 2
                 AND count(h.supply_fan_operating_status) + count(h.supply_fan_command) = 0
                 THEN TRUE ELSE FALSE END AS skipped
FROM ec_history h CROSS JOIN ec_parameters p
GROUP BY p.rule_number, p.require_run_proof;
-- Empty history produces no group, as the original source GROUP BY equipment_id does.
