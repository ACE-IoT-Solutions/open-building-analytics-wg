-- SHORT-CYCLE: whole-window chosen proof, observed partial-duty cycles and hourly floors.
-- History is one validated equipment. All window ages stay integer microseconds.
CREATE TEMP VIEW sr_sc_proof AS
WITH candidates AS (
    SELECT h.*,
           CASE WHEN chiller_electric_current IS NULL THEN NULL
                WHEN chiller_electric_current > 5.0 THEN 1.0 ELSE 0.0 END AS current_proof,
           CASE WHEN chiller_electric_power IS NULL THEN NULL
                WHEN chiller_electric_power > 1.0 THEN 1.0 ELSE 0.0 END AS power_proof
    FROM sr_history h
), selected AS (
    SELECT CASE
        WHEN MAX(boiler_operating_status) > 0.05 THEN 1
        WHEN MAX(compressor_operating_status) > 0.05 THEN 2
        WHEN MAX(chiller_operating_status) > 0.05 THEN 3
        WHEN MAX(current_proof) > 0.05 THEN 4
        WHEN MAX(power_proof) > 0.05 THEN 5
        WHEN COUNT(boiler_operating_status) > 0 THEN 1
        WHEN COUNT(compressor_operating_status) > 0 THEN 2
        WHEN COUNT(chiller_operating_status) > 0 THEN 3
        WHEN COUNT(current_proof) > 0 THEN 4
        WHEN COUNT(power_proof) > 0 THEN 5 ELSE 0 END AS proof_kind
    FROM candidates
)
SELECT h.row_no, h.epoch_us, p.proof_kind,
       CASE p.proof_kind WHEN 1 THEN boiler_operating_status
            WHEN 2 THEN compressor_operating_status WHEN 3 THEN chiller_operating_status
            WHEN 4 THEN current_proof WHEN 5 THEN power_proof ELSE NULL END AS value
FROM candidates h CROSS JOIN selected p;

CREATE TEMP VIEW sr_sc_valid AS
WITH classified AS (
    SELECT row_no, epoch_us,
           CASE WHEN value < 0.0 THEN 0.0 WHEN value >= 1.0 THEN 1.0 ELSE value END AS duty,
           CASE WHEN value <= 0.05 THEN 0 WHEN value >= 0.95 THEN 2 ELSE 1 END AS class
    FROM sr_sc_proof WHERE value IS NOT NULL
), neighbors AS (
    SELECT *, LAG(class) OVER (ORDER BY row_no) AS previous_class,
           LEAD(class) OVER (ORDER BY row_no) AS next_class,
           epoch_us - LAG(epoch_us) OVER (ORDER BY row_no) AS delta_back_us,
           LEAD(epoch_us) OVER (ORDER BY row_no) - epoch_us AS delta_forward_us
    FROM classified
)
SELECT *, delta_back_us IS NULL OR delta_back_us > 3600000000 AS breaks,
       CASE WHEN delta_forward_us > 0 AND delta_forward_us <= 3600000000
            THEN delta_forward_us ELSE 0 END AS valid_hold_us,
       delta_forward_us IS NOT NULL AND delta_forward_us <= 3600000000 AND
           next_class = 0 AS off_next,
       delta_forward_us IS NOT NULL AND delta_forward_us > 900000000 AND
           delta_forward_us <= 3600000000 AS coarse
FROM neighbors;

CREATE TEMP VIEW sr_sc_cycles AS
WITH positive AS (
    SELECT *, breaks OR previous_class = 0 AS run_start,
           NOT breaks AND previous_class = 0 AS seen_rise,
           class = 1 AND (breaks OR previous_class <> 1) AS chain_start
    FROM sr_sc_valid WHERE class > 0
), chains AS (
    SELECT *, SUM(CASE WHEN chain_start THEN 1 ELSE 0 END)
        OVER (ORDER BY row_no ROWS UNBOUNDED PRECEDING) AS chain_id FROM positive
), positions AS (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY chain_id, class ORDER BY row_no) - 1 AS position,
           MAX(CASE WHEN chain_start AND run_start THEN 1 ELSE 0 END)
               OVER (PARTITION BY chain_id) AS starts_run
    FROM chains
), closed AS (
    SELECT *, class = 1 AND ((starts_run = 1 AND position % 2 = 1) OR
                            (starts_run = 0 AND position % 2 = 0)) AS closes
    FROM positions
), opened AS (
    SELECT *, run_start OR COALESCE(LAG(closes) OVER (ORDER BY row_no), false) AS cycle_start
    FROM closed
), cycles AS (
    SELECT *, cycle_start AND (NOT run_start OR seen_rise) AS start_event,
           SUM(CASE WHEN cycle_start THEN 1 ELSE 0 END)
               OVER (ORDER BY row_no ROWS UNBOUNDED PRECEDING) AS cycle_id
    FROM opened
)
SELECT *, ROW_NUMBER() OVER (PARTITION BY cycle_id ORDER BY row_no) AS cycle_position
FROM cycles;

-- Store the multiplication separately from accumulation: no reassociation or fused operation.
CREATE TEMP TABLE sr_sc_terms AS
SELECT cycle_id, cycle_position,
       oba_fcu_primitive.op_mul(duty, sr_seconds(valid_hold_us)) AS term
FROM sr_sc_cycles;

CREATE TEMP VIEW sr_sc_cycle_totals AS
WITH RECURSIVE ordered(cycle_id, position, on_seconds) AS (
    SELECT DISTINCT cycle_id, CAST(0 AS BIGINT), CAST(0.0 AS DOUBLE PRECISION)
    FROM sr_sc_terms
    UNION ALL
    SELECT state.cycle_id, state.position + 1,
           oba_fcu_primitive.op_add(state.on_seconds, term.term)
    FROM ordered state JOIN sr_sc_terms term
      ON term.cycle_id = state.cycle_id AND term.cycle_position = state.position + 1
), endpoints AS (
    SELECT cycle_id, MAX(row_no) AS end_row,
           MAX(CASE WHEN start_event THEN 1 ELSE 0 END) AS seen_start,
           MAX(CASE WHEN closes OR off_next THEN 1 ELSE 0 END) AS seen_stop,
           MAX(cycle_position) AS positions
    FROM sr_sc_cycles GROUP BY cycle_id
)
SELECT endpoint.*, state.on_seconds
FROM endpoints endpoint JOIN ordered state
  ON state.cycle_id = endpoint.cycle_id AND state.position = endpoint.positions;

CREATE TEMP VIEW sr_sc_judged AS
WITH events AS (
    SELECT valid.row_no, valid.epoch_us,
           CASE WHEN valid.coarse THEN 1 ELSE 0 END AS coarse,
           CASE WHEN cycles.start_event THEN 1 ELSE 0 END AS start_event,
           CASE WHEN total.seen_start = 1 AND total.seen_stop = 1 AND
                     total.on_seconds < p.min_on_value THEN 1 ELSE 0 END AS short_event
    FROM sr_sc_valid valid LEFT JOIN sr_sc_cycles cycles USING (row_no)
    LEFT JOIN sr_sc_cycle_totals total ON total.end_row = valid.row_no
    CROSS JOIN sr_params p
), windows AS (
    SELECT row_no,
           CAST(SUM(start_event) OVER (
               ORDER BY epoch_us RANGE BETWEEN 3599999000 PRECEDING AND CURRENT ROW
           ) AS BIGINT) AS starts_hour,
           CAST(SUM(short_event) OVER (
               ORDER BY epoch_us RANGE BETWEEN 3599999000 PRECEDING AND CURRENT ROW
           ) AS BIGINT) AS shorts_hour,
           MAX(coarse) OVER (
               ORDER BY epoch_us RANGE BETWEEN 3599999000 PRECEDING AND CURRENT ROW
           ) AS coarse_hour
    FROM events
)
SELECT w.*, sr_count_gt(starts_hour, p.max_starts_literal) OR
              sr_count_ge(shorts_hour, p.min_short_literal) AS raw
FROM windows w CROSS JOIN sr_params p;

CREATE TEMP VIEW sr_series AS
SELECT h.row_no, h.epoch_us, h.physical_us,
       COALESCE(j.raw, false) AS raw, COALESCE(j.raw, false) AS confirmed,
       CASE WHEN j.row_no IS NULL OR (j.coarse_hour = 1 AND NOT j.raw)
            THEN 0 ELSE h.physical_us END AS counted_us,
       j.coarse_hour = 1 AND j.raw AND h.physical_us > 0 AS floor_fault
FROM sr_physical h LEFT JOIN sr_sc_judged j USING (row_no);

CREATE TEMP VIEW sr_summary AS
WITH amounts AS (
    SELECT CAST(SUM(CASE WHEN confirmed THEN counted_us ELSE 0 END) AS BIGINT) AS fault_us,
           CAST(SUM(counted_us) AS BIGINT) AS covered_us,
           MAX(CASE WHEN floor_fault THEN 1 ELSE 0 END) AS floor_fault
    FROM sr_series
), selected AS (
    SELECT MAX(proof_kind) AS proof_kind FROM sr_sc_proof
)
SELECT CASE WHEN p.proof_kind = 0 OR a.covered_us <= 0 THEN NULL
            ELSE sr_hours(a.fault_us) END AS fault_hours,
       CASE WHEN p.proof_kind = 0 OR a.covered_us <= 0 THEN 0.0
            ELSE sr_hours(a.covered_us) END AS covered_hours,
       CASE WHEN p.proof_kind = 0 OR a.covered_us <= 0 THEN NULL
            ELSE sr_percent(a.fault_us, a.covered_us) END AS fault_pct,
       CASE WHEN p.proof_kind = 0 THEN 'no_run_status'
            WHEN a.covered_us <= 0 THEN 'insufficient_trend'
            WHEN a.floor_fault = 1 THEN 'coarse_floor' ELSE 'assessed' END AS assessment
FROM amounts a CROSS JOIN selected p;
