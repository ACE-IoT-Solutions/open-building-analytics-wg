/** Source-observation presentation only; no rule evaluation or inferred bindings. */
export interface IllustrationColumn {
  key: string;
  label: string;
  unit: "temperature" | "percent" | "status";
}
export interface ObservationIllustration {
  id: string;
  condition: string;
  title: string;
  pattern: string;
  limits: string;
  clock: string;
  actuator: "cooling" | "outdoor_damper";
  columns: IllustrationColumn[];
}
const temperature = (key: string, label: string): IllustrationColumn => ({
  key,
  label,
  unit: "temperature",
});
const percent = (key: string, label: string): IllustrationColumn => ({
  key,
  label,
  unit: "percent",
});
const air = [
  temperature("supply_temperature_C", "Supply temperature"),
  temperature("mixed_temperature_C", "Mixed-air temperature"),
  temperature("outdoor_temperature_C", "Outdoor temperature"),
  temperature("return_temperature_C", "Return temperature"),
];
const cooling = [
  percent("cooling_command_percent", "Cooling command"),
  percent("cooling_feedback_percent", "Cooling valve position"),
];
const damper = [
  percent("outdoor_damper_command_percent", "Outdoor damper command"),
  percent("outdoor_damper_feedback_percent", "Outdoor damper position"),
];
const proof: IllustrationColumn = {
  key: "supply_fan_status",
  label: "Published supply-fan status",
  unit: "status",
};
const leak = {
  id: "cooling-valve-leak10",
  title: "LBNL simulation illustration: valve command zero, position 10%",
  pattern:
    "The published cooling-valve leakage scenario imposes a minimum-opening proxy. These rows request zero cooling and report 10% valve position; the paired baseline is near zero. Ten percent opening is not a measured 10% water-flow leak.",
  clock: "2018-04-25 06:01–10:00",
  actuator: "cooling" as const,
  columns: [...air, ...cooling, proof],
};
export const observationIllustrations: Record<string, ObservationIllustration> =
  {
    "g36.mzvav.fc08": {
      ...leak,
      condition: "FC08",
      limits:
        "This is a relevant leakage cause, not a complete state2 assessment. Heating command, qualified state endpoints, included fan temperature rise and every served group's mode history are unavailable. Source MAT and SAT remain their published measurements; no state is inferred.",
    },
    "g36.mzvav.fc14": {
      ...leak,
      condition: "FC14",
      limits:
        "This illustrates a possible leaking cooling valve, not a complete FC14 assessment. Published MAT/SAT are not qualified cooling-coil reference stations or exact coil ports. Sensor-pair geometry, included fan rise, heating command, diagnostic state and served-group mode history are unavailable; no coil-temperature bindings are invented.",
    },
    "g36.mzvav.fc10": {
      id: "outdoor-damper-stuck25-full-command",
      condition: "FC10",
      title: "LBNL simulation illustration: damper command 100%, position 25%",
      pattern:
        "The published stuck-25% outdoor-damper scenario requests full damper opening while position remains 25%, with a nonzero cooling command. The paired baseline follows its own controller request. Damper position is not measured outdoor-airflow fraction.",
      limits:
        "These actuator observations do not establish a complete diagnostic state3. Heating command, qualified endpoints, absolute time and every served group's mode history are unavailable. No state, airflow fraction or native verdict is calculated.",
      clock: "2018-01-02 09:14–13:13",
      actuator: "outdoor_damper",
      columns: [...air, ...damper, ...cooling, proof],
    },
    "g36.mzvav.fc06": {
      id: "outdoor-damper-stuck25-minimum-demand",
      condition: "FC06",
      title: "LBNL simulation illustration: damper command 10%, position 25%",
      pattern:
        "The published stuck-25% outdoor-damper scenario requests 10% damper opening while position remains 25%. This mismatch illustrates a possible excess-ventilation cause; neither value is an outdoor-airflow target or measured airflow percentage.",
      limits:
        "Actual minimum outdoor-airflow setpoint and qualified total-flow bindings are unavailable. No thermal ratio, flow target, diagnostic state or mode history is derived. These published air temperatures and actuator observations cannot establish a complete FC06 assessment.",
      clock: "2018-07-05 06:01–10:00",
      actuator: "outdoor_damper",
      columns: [...air, ...damper, proof],
    },
  };
