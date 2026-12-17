-- One long-form lane per required EWMA symbol; no cross-role borrowing.
CREATE TEMP TABLE apar_bank_sources AS
SELECT c.source_row, b.symbol, c.mode_reset, c.weight,
       CASE WHEN c.occupied = 1 AND c.mode IS NOT NULL THEN
           CASE b.symbol WHEN 'S' THEN c.supply_temperature
                         WHEN 'SP' THEN c.supply_target
                         WHEN 'M' THEN c.mixed_temperature
                         WHEN 'R' THEN c.return_temperature
                         WHEN 'O' THEN c.outdoor_temperature
                         WHEN 'h' THEN c.current_h
                         WHEN 'c' THEN c.current_c
                         WHEN 'd' THEN c.current_d END
           END AS current_value,
       CASE WHEN c.occupied = 1 AND c.mode IS NOT NULL THEN
           CASE b.symbol
               WHEN 'h' THEN c.heating_command IS NOT NULL AND c.current_h IS NULL
               WHEN 'c' THEN c.cooling_command IS NOT NULL AND c.current_c IS NULL
               WHEN 'd' THEN c.mixing_command IS NOT NULL
                            AND c.minimum_command IS NOT NULL AND c.current_d IS NULL
               ELSE FALSE END
           ELSE FALSE END AS invalid_current
FROM apar_clocks c CROSS JOIN apar_bank_roles b;

CREATE TEMP TABLE apar_filter_candidates AS
WITH RECURSIVE filtered(source_row, symbol, candidate) AS (
    SELECT source_row, symbol, current_value
    FROM apar_bank_sources WHERE source_row = 0
    UNION ALL
    SELECT n.source_row, n.symbol,
           CASE WHEN n.current_value IS NULL THEN NULL
                WHEN n.mode_reset = 1 OR f.candidate IS NULL
                          OR NOT oba_fcu_primitive.finite_value(f.candidate)
                    THEN n.current_value
                ELSE oba_fcu_primitive.op_add(
                    oba_fcu_primitive.op_mul(n.weight, n.current_value),
                    oba_fcu_primitive.op_mul(
                        oba_fcu_primitive.op_sub(1::DOUBLE PRECISION, n.weight),
                        f.candidate)) END
    FROM filtered f JOIN apar_bank_sources n
        ON n.source_row = f.source_row + 1 AND n.symbol = f.symbol
)
SELECT * FROM filtered;

CREATE TEMP TABLE apar_banks AS
SELECT s.source_row, s.symbol, s.current_value, s.invalid_current,
       CASE WHEN oba_fcu_primitive.finite_value(f.candidate)
            THEN f.candidate END AS bank_value,
       s.current_value IS NOT NULL
           AND (f.candidate IS NULL OR NOT oba_fcu_primitive.finite_value(f.candidate))
           AS bank_failed
FROM apar_bank_sources s JOIN apar_filter_candidates f
    ON s.source_row = f.source_row AND s.symbol = f.symbol;

CREATE TEMP TABLE apar_bank_values AS
SELECT c.source_row,
       MAX(CASE WHEN b.symbol = 'S' THEN b.bank_value END) AS s,
       MAX(CASE WHEN b.symbol = 'SP' THEN b.bank_value END) AS sp,
       MAX(CASE WHEN b.symbol = 'M' THEN b.bank_value END) AS m,
       MAX(CASE WHEN b.symbol = 'R' THEN b.bank_value END) AS r,
       MAX(CASE WHEN b.symbol = 'O' THEN b.bank_value END) AS o,
       MAX(CASE WHEN b.symbol = 'h' THEN b.bank_value END) AS h,
       MAX(CASE WHEN b.symbol = 'c' THEN b.bank_value END) AS c,
       MAX(CASE WHEN b.symbol = 'd' THEN b.bank_value END) AS d,
       MAX(CASE WHEN b.bank_failed THEN 1 ELSE 0 END) AS bank_arithmetic,
       MAX(CASE WHEN b.invalid_current THEN 1 ELSE 0 END) AS invalid_input,
       MAX(CASE WHEN b.symbol IS NOT NULL AND b.current_value IS NULL
                          AND NOT b.invalid_current THEN 1 ELSE 0 END) AS missing_input
FROM apar_clocks c LEFT JOIN apar_banks b ON c.source_row = b.source_row
GROUP BY c.source_row;
