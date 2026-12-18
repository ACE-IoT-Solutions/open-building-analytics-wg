-- Exact admitted microticks and explicit occupied status; no channel cells yet.
CREATE TEMP TABLE vpc_links AS
SELECT *,
       LAG(tick) OVER (ORDER BY source_row) AS previous_tick,
       LEAD(tick) OVER (ORDER BY source_row) AS next_tick
FROM vpc_input;

CREATE TEMP TABLE vpc_groups AS
SELECT *,
       previous_tick IS NOT NULL AND tick - previous_tick <> 60000000
           AS gap_before,
       SUM(CASE WHEN occupied IS NULL OR occupied <> 1
                     OR (previous_tick IS NOT NULL AND tick - previous_tick <> 60000000)
                THEN 1 ELSE 0 END)
           OVER (ORDER BY source_row ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
           AS occupied_group
FROM vpc_links;

CREATE TEMP TABLE vpc_onsets AS
SELECT *, MIN(CASE WHEN occupied = 1 THEN tick END)
           OVER (PARTITION BY occupied_group ORDER BY source_row
                 ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS occupied_start
FROM vpc_groups;

CREATE TEMP TABLE vpc_readiness AS
SELECT *,
       CASE WHEN occupied = 1 THEN tick - occupied_start END AS elapsed_ticks,
       CASE WHEN occupied IS NULL THEN 'unknown'
            WHEN occupied = 0 THEN 'unoccupied'
            WHEN tick - occupied_start < 3600000000 THEN 'warmup'
            ELSE 'ready' END AS occupied_state,
       CASE WHEN occupied IS NULL THEN 'unknown_occupancy'
            WHEN occupied = 0 THEN 'unoccupied'
            WHEN tick - occupied_start < 3600000000 THEN 'occupied_warmup'
            END AS state_reason,
       CASE WHEN next_tick - tick = 60000000 THEN 60::DOUBLE PRECISION
            ELSE 0::DOUBLE PRECISION END AS hold_seconds
FROM vpc_onsets;
