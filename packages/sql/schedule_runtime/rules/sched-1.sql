-- SCHED-1: source unoccupied fan operation, optionally within the inclusive comfort band.
-- Source units degreesC/status. One explicit equipment/site/binding; no inferred zone proof.
CREATE TEMP VIEW sr_raw AS
SELECT h.row_no, h.epoch_us, h.gap_after, h.physical_us,
       h.physical_us AS counted_us, h.physical_us AS streak_us,
       COALESCE(h.occupancy_status IS NOT NULL AND h.supply_fan_operating_status IS NOT NULL
           AND h.supply_fan_operating_status > 0.05 AND sr_unoccupied(h.occupancy_status)
           AND (h.zone_air_temperature IS NULL OR
                (h.zone_air_temperature >= p.comfort_low AND h.zone_air_temperature <= p.comfort_high)),
           false) AS raw
FROM sr_physical h CROSS JOIN sr_params p;
-- Install shared/elapsed.sql next, then shared/schedule-summary.sql.
