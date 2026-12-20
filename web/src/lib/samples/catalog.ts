/** Ten existing reference vectors. Presentation metadata never determines a verdict. */
export interface TraceSeries {
  role: string;
  label: string;
}
export interface TracePanel {
  title: string;
  unit: string;
  series: TraceSeries[];
  domain?: [number, number];
  ticks?: number[];
}
export interface SampleStory {
  id: string;
  ruleId: string;
  caseId: string;
  title: string;
  topic: string;
  description: string;
  notice: string;
  panels: TracePanel[];
  initialSample?: number;
}
const pressure: TracePanel[] = [
  {
    title: "Duct pressure & target",
    unit: "Pa",
    series: [
      { role: "discharge_air_static_pressure", label: "Measured pressure" },
      {
        role: "discharge_air_static_pressure_setpoint",
        label: "Pressure target",
      },
    ],
  },
  {
    title: "Fan command",
    unit: "%",
    domain: [0, 100],
    series: [{ role: "supply_fan_speed_command", label: "Fan speed command" }],
  },
];
const cooling: TracePanel[] = [
  {
    title: "Supply air & target",
    unit: "°C",
    series: [
      { role: "discharge_air_temperature", label: "Supply air" },
      {
        role: "discharge_air_temperature_setpoint",
        label: "Supply air target",
      },
    ],
  },
  {
    title: "Cooling command",
    unit: "%",
    domain: [0, 100],
    series: [
      {
        role: "cooling_valve_position_command",
        label: "Cooling valve command",
      },
    ],
  },
];
export const sampleStories: readonly SampleStory[] = [
  {
    id: "pressure-persistence",
    ruleId: "g36.mzvav.fc01",
    caseId: "default-timing",
    title: "The fan is trying. Pressure stays low.",
    topic: "Persistence",
    description:
      "A sustained pressure shortfall at full fan command. Follow the measured pressure, the target, and the delay before a confirmed fault appears.",
    notice:
      "The first five minutes warm the averaging window. The raw condition then persists for 30 minutes before confirmation. These are the card's default timings.",
    panels: pressure,
  },
  {
    id: "cooling-shortfall",
    ruleId: "g36.mzvav.fc13",
    caseId: "fault",
    title: "Full cooling, warm supply air.",
    topic: "Cooling",
    description:
      "The cooling valve is commanded fully open, but supply air stays above its target. The two traces make the shortfall visible.",
    notice:
      "This small vector disables averaging and uses a two-minute confirmation override. A command is a request, not proof that a valve moved.",
    panels: cooling,
  },
  {
    id: "cooling-comparison",
    ruleId: "g36.mzvav.fc13",
    caseId: "healthy",
    title: "A comparison without a fault flag.",
    topic: "Comparison",
    description:
      "Compare this reference case with the cooling shortfall. A measured trend alone is not a diagnosis; the native result supplies the assessment.",
    notice:
      "This vector disables averaging and confirmation delay. A clear flag applies to this rule and this example; it does not certify the equipment as healthy.",
    panels: cooling,
  },
  {
    id: "mixed-air",
    ruleId: "g36.mzvav.fc02",
    caseId: "default-timing",
    title: "Mixed air outside its possible range.",
    topic: "Sensor consistency",
    description:
      "Read mixed, return, and outdoor air together. The native rule checks its adjusted mixing bound after the independent temperature windows are ready.",
    notice:
      "Raw observations are shown here. The rule evaluates averaged temperatures with its stated error allowances; the diagram does not replace that calculation.",
    panels: [
      {
        title: "Mixing temperatures",
        unit: "°C",
        series: [
          { role: "mixed_air_temperature", label: "Mixed air" },
          { role: "return_air_temperature", label: "Return air" },
          {
            role: "outdoor_air_temperature_reference",
            label: "Outdoor air reference",
          },
        ],
      },
    ],
  },
  {
    id: "state-hunting",
    ruleId: "g36.mzvav.fc04",
    caseId: "fault",
    title: "An AHU that keeps changing its mind.",
    topic: "Cycling",
    description:
      "The operating-state code repeatedly switches between 1 and 2. See the observation window fill before the native transition check can be assessed.",
    notice:
      "This vector uses a two-minute window, a limit of two transitions, and a one-minute confirmation delay. The labels are source state codes.",
    panels: [
      {
        title: "AHU operating-state code",
        unit: "1",
        domain: [0, 3],
        ticks: [2, 1],
        series: [{ role: "operating_state", label: "Operating state" }],
      },
    ],
  },
  {
    id: "flat-sensor",
    ruleId: "oba.sensor.flatline",
    caseId: "fault",
    title: "A signal that stops changing.",
    topic: "Sensor behavior",
    description:
      "The sensor stays constant while the equipment is running. A flat-looking line becomes assessable only after the full observation window.",
    notice:
      "This normalized teaching signal uses a two-minute window and a one-minute confirmation delay. A steady process can also produce a flat signal; investigate the context.",
    panels: [
      {
        title: "Normalized sensor reading",
        unit: "1",
        series: [{ role: "sensor_value", label: "Sensor reading" }],
      },
    ],
  },
  {
    id: "exact-boundary",
    ruleId: "g36.mzvav.fc01",
    caseId: "boundary-pressure",
    title: "At the allowance, not beyond it.",
    topic: "Boundary",
    description:
      "Measured pressure is exactly 25 Pa below its target. This strict comparison does not flag equality at the configured error allowance.",
    notice:
      "The two pressure levels are 225 and 250 Pa. The raw and confirmed lanes remain clear. This case uses no averaging and a two-minute confirmation setting.",
    panels: pressure,
  },
  {
    id: "missing-temperature",
    initialSample: 1,
    ruleId: "g36.mzvav.fc13",
    caseId: "missing-discharge_air_temperature",
    title: "A missing reading is a real gap.",
    topic: "Missing data",
    description:
      "Supply-air temperature disappears for one sample. Its line breaks and the native assessment becomes unknown, even though the target remains available.",
    notice:
      "The missing value is neither filled nor drawn as zero. This vector uses no averaging or confirmation delay, making the unknown interval easy to inspect.",
    panels: cooling,
  },
  {
    id: "fan-off",
    ruleId: "g36.mzvav.fc13",
    caseId: "gate-off",
    title: "The same temperatures. The fan is off.",
    topic: "Applicability",
    description:
      "The temperatures resemble a cooling problem, but the fan proof is off. The native rule withholds assessment instead of calling the equipment healthy.",
    notice:
      "Inspect the fan-proof trace and the unassessed lanes together. Applicability matters as much as the apparent measurement difference.",
    panels: [
      cooling[0],
      {
        title: "Fan operating proof",
        unit: "1",
        domain: [0, 1],
        ticks: [1, 0],
        series: [
          {
            role: "supply_fan_operating_status",
            label: "Fan proof (0 off, 1 on)",
          },
        ],
      },
    ],
  },
  {
    id: "sampling-gap",
    ruleId: "g36.mzvav.fc01",
    caseId: "gap",
    title: "A long silence resets the evidence.",
    topic: "Sampling",
    description:
      "A 65-minute-40-second sampling gap interrupts a persistent pressure shortfall. The chart preserves elapsed time and breaks the observation line across the gap.",
    notice:
      "The maximum covered gap is one hour. The native confirmation streak restarts after the silence. The long empty region is intentional, not missing chart rendering.",
    panels: pressure,
  },
];
export function sampleForRule(ruleId: string) {
  return sampleStories.find((story) => story.ruleId === ruleId);
}
