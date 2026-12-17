# Missing identities and source locators

All54 rows are source-only. Full roles/units, original tuning controls and unresolved
hand-case questions are in the linked machine-readable ledger; no goldens were authored.

| Source ID | Cluster | Literal SQL file | Pandas compute |
|---|---|---|---|
| AVG-ZONE-TEMP | zone-statistics | `avg_zone_temp.sql` | `SQL-only` |
| CHW-2 | chw-full-pump | `chw2_dp_low.sql` | `chw2` |
| CHW-3 | chw-supply-band | `chw3_supply_band.sql` | `chw3` |
| CHW-4 | chw-full-pump | `chw4_flow_high.sql` | `chw4` |
| CHW-NOLOAD-1 | chw-no-load | `chw_noload_1.sql` | `__import__('open_fdd.rules.economizer_weather', fromlist=['chw_noload1_compute']).chw_noload1_compute` |
| COIL-PERF | coil-response | `coil_perf.sql` | `coil_perf` |
| CW-APR-1 | cw-high-approach | `cw_apr_1.sql` | `cw_apr` |
| CW-FAN-1 | cw-high-approach | `cw_fan_1.sql` | `cw_fan_excess` |
| CW-OPT-1 | cw-optimization | `cw_opt_1.sql` | `cw_opt` |
| ECON-7 | free-cooling-opportunity | `econ7_ok_not_economizing.sql` | `__import__('open_fdd.rules.economizer_weather', fromlist=['econ7_compute']).econ7_compute` |
| FAN-RUNTIME-HOURS | fan-runtime-summary | `fan_runtime_hours.sql` | `SQL-only` |
| FAULT-ELAPSED-HOURS | zone-elapsed-summary | `fault_elapsed_hours.sql` | `SQL-only` |
| FCU-CLG-COIL | fcu-commanded-coils | `fcu_clg_coil.sql` | `fcu_clg_coil` |
| FCU-CO2-DAMPER | fcu-co2-damper | `fcu_co2_damper.sql` | `fcu_co2_damper` |
| FCU-DAMPER-POS | fcu-damper-feedback | `fcu_damper_pos.sql` | `fcu_damper_pos` |
| FCU-DEADBAND | fcu-deadband | `fcu_deadband.sql` | `fcu_deadband` |
| FCU-HTG-COIL | fcu-commanded-coils | `fcu_htg_coil.sql` | `fcu_htg_coil` |
| FCU-MODE-CYCLE | fcu-mode-transitions | `fcu_mode_cycle.sql` | `fcu_mode_cycle` |
| FCU-SENSOR-NULL | fcu-missing-sensor | `fcu_sensor_null.sql` | `fcu_sensor_null` |
| FCU-VALVE-PASS-CLG | fcu-passing-valves | `fcu_valve_pass_clg.sql` | `fcu_valve_pass_clg` |
| FCU-VALVE-PASS-HTG | fcu-passing-valves | `fcu_valve_pass_htg.sql` | `fcu_valve_pass_htg` |
| FILTER-LOAD | filter-baseline | `filter_load.sql` | `filter_load` |
| HP-1 | heatpump-cold-discharge | `hp1_discharge_cold.sql` | `hp1` |
| HW-OAT-1 | hot-water-weather | `hw_oat_1.sql` | `__import__('open_fdd.rules.economizer_weather', fromlist=['hw_oat1_compute']).hw_oat1_compute` |
| MECH-OAT-1 | mechanical-oat | `mech_oat_1.sql` | `__import__('open_fdd.rules.economizer_weather', fromlist=['mech_oat1_compute']).mech_oat1_compute` |
| OAT-METEO | weather-difference | `oat_meteo_fault.sql` | `oat_vs_meteo` |
| PID-HUNT-1 | pid-hunting | `pid_hunt_1.sql` | `_pid_hunt_1` |
| SV-FLATLINE | sensor-flatline | `sv_flatline.sql` | `_sweep_flatline` |
| SV-RANGE | sensor-range | `sv_range.sql` | `_sweep_range` |
| SV-RATE | sensor-rate-screen | `sv_rate.sql` | `_sv_rate_compute` |
| SV-SPIKE | sensor-spike | `sv_spike.sql` | `_sweep_spike` |
| SV-STALE | sensor-stale | `sv_stale.sql` | `_sweep_stale` |
| TRIM-3 | hydronic-reset | `trim3_hwst.sql` | `trim3` |
| TRIM-4 | hydronic-reset | `trim4_chw_reset.sql` | `trim4` |
| UTIL-INTERVAL | interval-energy-utility | `util_interval_fault.sql` | `SQL-only` |
| UTIL-MONTHLY | monthly-energy-utility | `util_monthly_fault.sql` | `SQL-only` |
| VAV-1 | occupied-temperature | `vav1_comfort_fault.sql` | `vav1` |
| VAV-2 | unoccupied-setback | `vav2_night_setback.sql` | `vav2` |
| VAV-3 | reheat-warm-oat | `vav3_excessive_reheat.sql` | `vav3` |
| VAV-4 | terminal-open-sustain | `vav4_damper_full_open.sql` | `vav4` |
| VAV-5 | terminal-flow-bias | `vav5_airflow_bias.sql` | `vav5` |
| VAV-6 | reheat-free-cooling | `vav6_reheat_free_cool.sql` | `vav6` |
| VAV-7 | terminal-minimum-flow | `vav7_min_airflow.sql` | `vav7` |
| VAV-AHU-LEAVE | terminal-feed-temperature | `vav_ahu_leave.sql` | `vav_vs_ahu_leave` |
| VAV-REHEAT | reheat-no-rise | `vav_reheat.sql` | `vav_reheat_stuck` |
| VAV-REHEAT-LEAK | reheat-leak | `vav_reheat_leak.sql` | `vav_reheat_leak` |
| WX-1 | weather-step | `wx1_oa_spike.sql` | `wx1` |
| XS-CLIP | cross-clipping | `xs_clip.sql` | `__import__('open_fdd.rules.cross_sensor', fromlist=['xs_clip']).xs_clip` |
| XS-COPY | cross-copy | `xs_copy.sql` | `__import__('open_fdd.rules.cross_sensor', fromlist=['xs_copy']).xs_copy` |
| XS-MIX | cross-mixing | `xs_mix.sql` | `__import__('open_fdd.rules.cross_sensor', fromlist=['xs_mix']).xs_mix` |
| ZONE-CO2-HI | occupied-co2 | `zone_co2_hi.sql` | `zone_co2_hi` |
| ZONE-COMFORT-PCT | zone-comfort-summary | `zone_comfort_pct.sql` | `SQL-only` |
| ZONE-RH | occupied-humidity | `zone_rh.sql` | `zone_rh` |
| ZONE-TEMP-SP | occupied-setpoint | `zone_temp_sp.sql` | `zone_temp_sp` |
