-- The relation adapter supplies literal TZif counts/types/transitions/footer DATA.
-- No host clock, host zoneinfo or server TZDB participates.
-- aircx_zone_footer(has_footer, has_daylight, standard_sign/hours/minutes/seconds,
--                   daylight_default, daylight_sign/hours/minutes/seconds)
-- aircx_footer_rules(event_kind, rule_kind, rule_day, rule_month, rule_week,
--                    rule_weekday, clock_sign/hours/minutes/seconds, basis)
CREATE TEMP TABLE aircx_zone_offsets AS
WITH standard AS (
    SELECT *, -standard_sign * (standard_hours * 3600
              + standard_minutes * 60 + standard_seconds) AS standard_offset
    FROM aircx_zone_footer
)
SELECT *, CASE WHEN daylight_default THEN standard_offset + 3600
               ELSE -daylight_sign * (daylight_hours * 3600
                    + daylight_minutes * 60 + daylight_seconds) END AS daylight_offset
FROM standard;

-- Strip the integer remainder BEFORE the ordinary division. Every numerator is
-- a multiple of86400000000 (2^13 divides it), hence exactly representable on the
-- admitted UTC span; its resulting small integral day quotient is exact too.
CREATE TEMP TABLE aircx_utc_years AS
SELECT DISTINCT CAST(EXTRACT(YEAR FROM DATE '1970-01-01' + CAST(
    CAST((tick - MOD(tick, CAST(86400000000 AS BIGINT))) / 86400000000 AS BIGINT)
    - CASE WHEN tick < 0 AND MOD(tick, CAST(86400000000 AS BIGINT)) <> 0 THEN 1 ELSE 0 END
    AS INTEGER)) AS BIGINT) AS year
FROM aircx_utc_ticks
WHERE tick IS NOT NULL;

CREATE TEMP TABLE aircx_footer_years AS
SELECT DISTINCT y.year + delta.year_delta AS year
FROM aircx_utc_years y
CROSS JOIN (VALUES (-1), (0), (1)) AS delta(year_delta)
WHERE y.year + delta.year_delta BETWEEN 0 AND 10000;

CREATE TEMP TABLE aircx_footer_year_data AS
SELECT year,
       MOD(year, 4) = 0 AND (MOD(year, 100) <> 0 OR MOD(year, 400) = 0) AS leap,
       CAST(365 * CAST(year - 1970 AS BIGINT)
         + CAST(FLOOR(CAST(year - 1 AS DECIMAL(38, 0)) / 4) AS BIGINT) - 492
         - CAST(FLOOR(CAST(year - 1 AS DECIMAL(38, 0)) / 100) AS BIGINT) + 19
         + CAST(FLOOR(CAST(year - 1 AS DECIMAL(38, 0)) / 400) AS BIGINT) - 4
         AS BIGINT) AS first_day
FROM aircx_footer_years;

CREATE TEMP TABLE aircx_footer_months AS
SELECT y.*, r.*, m.prefix_days,
       m.ordinary_length + CASE WHEN y.leap AND m.month = 2 THEN 1 ELSE 0 END AS month_length,
       y.first_day + m.prefix_days
           + CASE WHEN y.leap AND m.month > 2 THEN 1 ELSE 0 END AS month_first_day
FROM aircx_footer_year_data y
CROSS JOIN aircx_footer_rules r
LEFT JOIN aircx_month_data m ON r.rule_month = m.month;

CREATE TEMP TABLE aircx_footer_month_candidates AS
SELECT *, 1 + MOD(rule_weekday
          - MOD(MOD(month_first_day + 4, 7) + 7, 7) + 7, 7)
          + (rule_week - 1) * 7 AS candidate_day
FROM aircx_footer_months;

CREATE TEMP TABLE aircx_footer_days AS
SELECT *,
       CASE WHEN rule_kind = 'ordinal' THEN first_day + rule_day
            WHEN rule_kind = 'julian-no-leap' THEN first_day + rule_day - 1
                 + CASE WHEN leap AND rule_day >= 60 THEN 1 ELSE 0 END
            ELSE month_first_day + candidate_day - 1
                 - CASE WHEN candidate_day > month_length THEN 7 ELSE 0 END END AS event_day
FROM aircx_footer_month_candidates;

CREATE TEMP TABLE aircx_footer_events AS
SELECT r.year, r.event_kind,
       event_day * CAST(86400 AS BIGINT)
       + CAST(clock_sign AS BIGINT) * (clock_hours * 3600 + clock_minutes * 60 + clock_seconds)
       - CASE WHEN basis IN ('u', 'g', 'z') THEN 0
              WHEN basis = 's' OR event_kind = 'start' THEN z.standard_offset
              ELSE z.daylight_offset END AS event_seconds,
       CASE WHEN event_kind = 'start' THEN z.daylight_offset ELSE z.standard_offset END
           AS offset_seconds
FROM aircx_footer_days r
CROSS JOIN aircx_zone_offsets z
WHERE z.has_footer AND z.has_daylight;
