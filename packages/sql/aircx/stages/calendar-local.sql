-- Original points use row_ordinal as point_ordinal in aircx_zone_requests.
CREATE TEMP TABLE aircx_local_integers AS
SELECT c.*, z.offset_seconds, c.tick + z.offset_seconds * CAST(1000000 AS BIGINT) AS local_tick
FROM aircx_utc_ticks c
JOIN aircx_zone_matches z ON z.point_ordinal = c.row_ordinal;

CREATE TEMP TABLE aircx_local_day_numbers AS
SELECT *, CAST((local_tick - MOD(local_tick, CAST(86400000000 AS BIGINT)))
                   / 86400000000 AS BIGINT)
          - CASE WHEN local_tick < 0 AND MOD(local_tick, CAST(86400000000 AS BIGINT)) <> 0
                 THEN 1 ELSE 0 END AS local_day_number
FROM aircx_local_integers;

CREATE TEMP TABLE aircx_local_dates AS
SELECT *, DATE '1970-01-01' + CAST(local_day_number AS INTEGER) AS local_date,
       local_tick - local_day_number * CAST(86400000000 AS BIGINT) AS local_within_day
FROM aircx_local_day_numbers;

CREATE TEMP TABLE aircx_local_clock_facts AS
SELECT *, CAST(EXTRACT(YEAR FROM local_date) AS BIGINT) AS local_year,
       CAST(FLOOR(CAST(local_within_day AS DECIMAL(38, 0)) / 60000000) AS BIGINT) AS local_minute,
       MOD(MOD(local_day_number + 3, 7) + 7, 7) AS weekday_monday_zero
FROM aircx_local_dates;
