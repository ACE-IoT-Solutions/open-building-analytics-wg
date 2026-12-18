-- Heating command NULL is COALESCE0. The equal-target hole selects no subtraction.
CREATE TEMP TABLE ec_heat_branch AS
SELECT h.*, CASE WHEN NOT assessed OR preheat_heating_coil_outlet_air_temperature IS NULL
                          OR discharge_air_temperature_setpoint IS NULL
                          OR outdoor_air_intake_temperature IS NULL
                          OR coalesce(heating_valve_position_command, 0) <= p.heating_open THEN 0
                 WHEN outdoor_air_intake_temperature > discharge_air_temperature_setpoint THEN 1
                 WHEN outdoor_air_intake_temperature < discharge_air_temperature_setpoint THEN 2
                 ELSE 0 END AS selected_branch
FROM ec_ready h CROSS JOIN ec_parameters p;
CREATE TEMP TABLE ec_heat_difference AS
SELECT *, CASE WHEN selected_branch = 1 THEN oba_fcu_primitive.op_sub(
                       preheat_heating_coil_outlet_air_temperature, outdoor_air_intake_temperature)
               WHEN selected_branch = 2 THEN oba_fcu_primitive.op_sub(
                       preheat_heating_coil_outlet_air_temperature,
                       discharge_air_temperature_setpoint)
               ELSE NULL END AS difference
FROM ec_heat_branch;
CREATE TEMP TABLE ec_raw AS
SELECT row_id, tick, proof_active,
       CASE WHEN selected_branch <> 0 AND oba_fcu_primitive.finite_value(difference)
                          AND difference > p.preheat_over THEN TRUE ELSE FALSE END AS raw_fault,
       CASE WHEN selected_branch <> 0 AND NOT oba_fcu_primitive.finite_value(difference)
            THEN TRUE ELSE FALSE END AS range_error
FROM ec_heat_difference CROSS JOIN ec_parameters p;
