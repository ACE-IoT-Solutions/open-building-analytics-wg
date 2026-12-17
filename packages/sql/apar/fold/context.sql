-- APAR current context only. No filtered values participate in classification.
CREATE TEMP TABLE apar_clock AS
SELECT h.*, p.*,
       LAG(unix_seconds) OVER (ORDER BY source_row) AS previous_seconds,
       LEAD(unix_seconds) OVER (ORDER BY source_row) AS next_seconds
FROM apar_input h CROSS JOIN apar_params p;

CREATE TEMP TABLE apar_current AS
SELECT *,
       CASE WHEN occupied_value = 1 THEN 1
            WHEN occupied_value = 0 THEN 0 END AS occupied,
       CASE WHEN heating_command BETWEEN 0 AND 100
            THEN oba_fcu_primitive.op_div(heating_command, 100::DOUBLE PRECISION)
            END AS current_h,
       CASE WHEN cooling_command BETWEEN 0 AND 100
            THEN oba_fcu_primitive.op_div(cooling_command, 100::DOUBLE PRECISION)
            END AS current_c,
       CASE WHEN mixing_command BETWEEN 0 AND 100
                  AND minimum_command >= 0 AND minimum_command < 100
            THEN oba_fcu_primitive.op_div(
                oba_fcu_primitive.op_sub(mixing_command, minimum_command),
                oba_fcu_primitive.op_sub(100::DOUBLE PRECISION, minimum_command))
            END AS current_d,
       CASE WHEN previous_seconds IS NULL THEN FALSE
            ELSE oba_fcu_primitive.op_sub(unix_seconds, previous_seconds) <> 60
            END AS gap_before,
       CASE WHEN oba_fcu_primitive.op_sub(next_seconds, unix_seconds) = 60
            THEN 60::DOUBLE PRECISION ELSE 0::DOUBLE PRECISION END AS held_seconds
FROM apar_clock;

CREATE TEMP TABLE apar_context_reasons AS
SELECT *,
       CASE WHEN occupied_value IS NULL THEN 'unknown_occupancy'
            WHEN occupied IS NULL THEN 'invalid_occupancy'
            WHEN occupied = 0 THEN 'unoccupied'
            WHEN context_kind = 'supplied' THEN
                CASE WHEN supplied_mode IS NULL THEN 'missing_mode'
                     WHEN supplied_mode NOT IN (1, 2, 3, 4, 5) THEN 'invalid_mode' END
            WHEN heating_command IS NULL OR cooling_command IS NULL
                      OR mixing_command IS NULL THEN 'missing_command'
            WHEN heating_command NOT BETWEEN 0 AND 100
                      OR cooling_command NOT BETWEEN 0 AND 100
                      OR mixing_command NOT BETWEEN 0 AND 100 THEN 'invalid_command'
            WHEN minimum_command IS NULL THEN 'missing_endpoint'
            WHEN minimum_command < 0 OR minimum_command >= 100 THEN 'invalid_endpoint'
            END AS context_reason
FROM apar_current;

CREATE TEMP TABLE apar_classified AS
SELECT *,
       CASE WHEN context_reason IS NOT NULL THEN NULL
            WHEN context_kind = 'supplied' THEN CAST(supplied_mode AS INTEGER)
            WHEN current_h > eh AND current_d < ed AND current_c < ec THEN 1
            WHEN current_h < eh AND current_d > ed
                      AND current_d < 1 - ed AND current_c < ec THEN 2
            WHEN current_h < eh AND current_d > 1 - ed AND current_c > ec THEN 3
            WHEN current_h < eh AND current_d < ed AND current_c > ec THEN 4
            ELSE 5 END AS mode
FROM apar_context_reasons;

CREATE TEMP TABLE apar_context AS
SELECT c.*,
       EXISTS (SELECT 1 FROM apar_allowed_modes a WHERE a.mode = c.mode) AS supported,
       CASE WHEN occupied IS NULL THEN FALSE
            WHEN occupied = 0 THEN FALSE
            WHEN mode IS NULL THEN TRUE
            ELSE EXISTS (SELECT 1 FROM apar_allowed_modes a WHERE a.mode = c.mode)
            END AS active,
       LAG(mode) OVER (ORDER BY source_row) AS previous_mode,
       LAG(occupied) OVER (ORDER BY source_row) AS previous_occupied
FROM apar_classified c;
