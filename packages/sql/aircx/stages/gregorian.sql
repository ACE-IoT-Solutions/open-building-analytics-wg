-- Pure integer Gregorian source coordinates. No server timezone database,
-- TIMESTAMP cast, binary64 epoch or host datetime conversion is involved.
-- aircx_clock_fields: row_ordinal, kind, epoch_micros, year, month, day, hour,
--                     minute, second, microsecond, lexical_error.
CREATE TEMP TABLE aircx_month_data AS
SELECT * FROM (VALUES
    (1, 0, 31), (2, 31, 28), (3, 59, 31), (4, 90, 30),
    (5, 120, 31), (6, 151, 30), (7, 181, 31), (8, 212, 31),
    (9, 243, 30), (10, 273, 31), (11, 304, 30), (12, 334, 31)
) AS months(month, prefix_days, ordinary_length);

CREATE TEMP TABLE aircx_utc_days AS
SELECT c.*,
       MOD(c.year, 4) = 0 AND (MOD(c.year, 100) <> 0 OR MOD(c.year, 400) = 0) AS leap,
       m.ordinary_length + CASE WHEN m.month = 2 AND MOD(c.year, 4) = 0
             AND (MOD(c.year, 100) <> 0 OR MOD(c.year, 400) = 0) THEN 1 ELSE 0 END AS month_length,
       CAST(365 * CAST(c.year - 1970 AS BIGINT)
           + CAST(FLOOR(CAST(c.year - 1 AS DECIMAL(38, 0)) / 4) AS BIGINT) - 492
           - CAST(FLOOR(CAST(c.year - 1 AS DECIMAL(38, 0)) / 100) AS BIGINT) + 19
           + CAST(FLOOR(CAST(c.year - 1 AS DECIMAL(38, 0)) / 400) AS BIGINT) - 4
           + m.prefix_days + c.day - 1
           + CASE WHEN c.month > 2 AND MOD(c.year, 4) = 0
                  AND (MOD(c.year, 100) <> 0 OR MOD(c.year, 400) = 0) THEN 1 ELSE 0 END
           AS BIGINT) AS days_from_epoch
FROM aircx_clock_fields c
LEFT JOIN aircx_month_data m ON c.month = m.month;

CREATE TEMP TABLE aircx_utc_ticks AS
SELECT row_ordinal,
       CASE WHEN lexical_error IS NOT NULL THEN CAST(NULL AS BIGINT)
            WHEN kind = 'epoch' THEN epoch_micros
            WHEN day > month_length THEN CAST(NULL AS BIGINT)
            ELSE days_from_epoch * CAST(86400000000 AS BIGINT)
               + CAST(hour AS BIGINT) * 3600000000
               + CAST(minute AS BIGINT) * 60000000
               + CAST(second AS BIGINT) * 1000000 + microsecond END AS tick,
       CASE WHEN lexical_error IS NOT NULL THEN lexical_error
            WHEN kind <> 'epoch' AND day > month_length THEN 'invalid_timestamp'
            ELSE CAST(NULL AS TEXT) END AS clock_error
FROM aircx_utc_days;

CREATE TEMP TABLE aircx_original_tick_order AS
SELECT *, LAG(tick) OVER (ORDER BY row_ordinal) AS previous_tick
FROM aircx_utc_ticks;
-- Local representation errors are added before selecting the earliest ordinal.
-- Do not raise a later lexical failure ahead of an earlier invalid calendar row.
