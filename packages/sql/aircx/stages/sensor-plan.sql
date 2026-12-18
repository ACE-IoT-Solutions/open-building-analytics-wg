-- Independent completed tests use stable event-row identities. Memberships are
-- actual accepted observations; no retrospective fill or synthetic endpoint.
CREATE TEMP TABLE aircx_sensor_records AS
SELECT 2 * emitted_row AS record_id, 'mixing' AS test_id,
       'econ.sensor.mixing' AS collector_id, emitted_row, emitted_tick,
       first_row, last_row, first_tick, last_tick, sample_count, reason
FROM aircx_mixing_events
UNION ALL
SELECT 2 * emitted_row + 1, 'fullyOpen', 'econ.sensor.fully-open', emitted_row, emitted_tick,
       first_row, last_row, first_tick, last_tick, sample_count, CAST(NULL AS TEXT)
FROM aircx_open_events;

CREATE TEMP TABLE aircx_sensor_members AS
SELECT r.record_id, m.row_ordinal
FROM aircx_sensor_records r JOIN aircx_mixing_members m ON m.first_row = r.first_row
WHERE r.test_id = 'mixing' AND m.row_ordinal <= r.last_row
UNION ALL
SELECT r.record_id, m.row_ordinal
FROM aircx_sensor_records r JOIN aircx_open_members m ON m.first_row = r.first_row
WHERE r.test_id = 'fullyOpen' AND m.row_ordinal <= r.last_row;

-- This is source-declared metric/component data, never caller-driven SQL.
CREATE TEMP TABLE aircx_sensor_metric_plan AS
SELECT 'mixing' AS test_id, 1 AS phase, 'meanOutdoorMinusMixed' AS metric_name,
       'outdoorMinusMixedAbove' AS component_name, 'outdoorTemperature' AS left_role,
       'mixedTemperature' AS right_role, FALSE AS absolute_value,
       'mixingAllowance' AS parameter_name
UNION ALL SELECT 'mixing', 2, 'meanReturnMinusMixed', 'returnMinusMixedAbove',
       'returnTemperature', 'mixedTemperature', FALSE, 'mixingAllowance'
UNION ALL SELECT 'mixing', 3, 'meanMixedMinusOutdoor', 'mixedMinusOutdoorAbove',
       'mixedTemperature', 'outdoorTemperature', FALSE, 'mixingAllowance'
UNION ALL SELECT 'mixing', 4, 'meanMixedMinusReturn', 'mixedMinusReturnAbove',
       'mixedTemperature', 'returnTemperature', FALSE, 'mixingAllowance'
UNION ALL SELECT 'fullyOpen', 1, 'meanAbsoluteOutdoorMixedDifference',
       'meanAbsoluteDifferenceAbove', 'outdoorTemperature', 'mixedTemperature', TRUE,
       'openAllowance';

CREATE TEMP TABLE aircx_sensor_metrics (
    record_id BIGINT, metric_name TEXT, value DOUBLE PRECISION, reason TEXT
);
CREATE TEMP TABLE aircx_sensor_components (
    record_id BIGINT, phase BIGINT, component_name TEXT, truth BOOLEAN
);
