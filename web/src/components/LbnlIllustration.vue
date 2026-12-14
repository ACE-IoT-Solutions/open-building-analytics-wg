<script setup lang="ts">
import { computed, onMounted, ref, shallowRef } from "vue";
import ObservationChart from "./ObservationChart.vue";
import LbnlObservationIllustration from "./LbnlObservationIllustration.vue";
import { observationIllustrations } from "../lib/lbnl-illustrations";
const props = defineProps<{ imperial: boolean; ruleId?: string }>();
interface Observation {
  source_timestamp_unqualified: string;
  elapsed_seconds: number;
  supply_temperature_C: number;
  supply_setpoint_C: number;
  cooling_command_percent: number;
  cooling_feedback_percent: number;
}
const base = "./datasets/lbnl-sdahu/";
const fault = shallowRef<Observation[]>([]);
const baseline = shallowRef<Observation[]>([]);
const error = ref("");
const sample = ref(0);
const unit = computed(() => (props.imperial ? "°F" : "°C"));
const temperatureText = (value: number) =>
  `${temperature(value).toFixed(2)} ${unit.value}`;
const temperature = (value: number) =>
  props.imperial ? value * 1.8 + 32 : value;
const temperatureSeries = computed(() => [
  {
    label: "Stuck-valve scenario supply temperature",
    values: fault.value.map((row) => temperature(row.supply_temperature_C)),
  },
  {
    label: "Baseline supply temperature",
    values: baseline.value.map((row) => temperature(row.supply_temperature_C)),
  },
  {
    label: "Scenario supply target",
    values: fault.value.map((row) => temperature(row.supply_setpoint_C)),
  },
]);
const valveSeries = computed(() => [
  {
    label: "Stuck-valve scenario command",
    values: fault.value.map((row) => row.cooling_command_percent),
  },
  {
    label: "Stuck-valve scenario position",
    values: fault.value.map((row) => row.cooling_feedback_percent),
  },
  {
    label: "Baseline valve position",
    values: baseline.value.map((row) => row.cooling_feedback_percent),
  },
]);
const times = computed(() => fault.value.map((row) => row.elapsed_seconds));
async function read(name: string): Promise<Observation[]> {
  const response = await fetch(base + name);
  if (!response.ok)
    throw new Error(`Illustration data unavailable (${response.status})`);
  // Immutable packaged CSV has a checked unquoted header and finite numeric cells.
  const [header, ...lines] = (await response.text()).trim().split(/\r?\n/);
  const keys = header.split(",");
  return lines.map(
    (line) =>
      Object.fromEntries(
        line
          .split(",")
          .map((value, index) => [keys[index], index ? Number(value) : value]),
      ) as unknown as Observation,
  );
}
onMounted(async () => {
  if (props.ruleId && observationIllustrations[props.ruleId]) return;
  try {
    const [f, b] = await Promise.all([
      read("fault-plot-observations.csv"),
      read("baseline-plot-observations.csv"),
    ]);
    fault.value = f;
    baseline.value = b;
  } catch (failure) {
    error.value = String(failure);
  }
});
</script>
<template>
  <LbnlObservationIllustration
    v-if="ruleId && observationIllustrations[ruleId]"
    :key="ruleId"
    :illustration="observationIllustrations[ruleId]"
    :imperial="imperial"
  />
  <section v-else class="dataset-illustration">
    <h2>LBNL simulation illustration: command and valve motion differ</h2>
    <p>
      This published stuck-25% cooling-valve scenario shows a full cooling
      command, a valve position fixed at 25%, and supply air above its target.
      The paired baseline on the same source clock tracks the target with a
      modulating valve. This is simulated observational data, separate from the
      hand-derived conformance examples.
    </p>
    <p>
      <strong>Illustration only; no complete FC13 assessment.</strong> Source
      times have no declared UTC offset. Heating command, a qualified
      diagnostic-state endpoint and every served group's mode history are
      unavailable. State, absolute time and missing observations have not been
      invented. No raw/confirmed bands or fault duration are calculated from
      this extract.
    </p>
    <p>
      240 one-minute observations span source clock 2018-07-05 06:01–10:00 (239
      elapsed minutes). This window was selected after inspection for a visible
      pattern; it is not a blind benchmark or a threshold calibration.
    </p>
    <p v-if="error" role="alert">{{ error }}</p>
    <template v-else-if="fault.length">
      <ObservationChart
        title="Supply temperature and target"
        :unit="unit"
        :times="times"
        :series="temperatureSeries"
        :sample="sample"
      />
      <ObservationChart
        title="Cooling command and actual valve position"
        unit="%"
        :times="times"
        :series="valveSeries"
        :sample="sample"
      />
      <label
        >Illustration sample
        <input
          v-model.number="sample"
          type="range"
          min="0"
          :max="fault.length - 1"
          step="1"
      /></label>
      <p>
        Source clock {{ fault[sample].source_timestamp_unqualified }} ·
        {{ times[sample] / 60 }} elapsed minutes · UTC offset unknown.
      </p>
      <p>
        Displayed values are rounded to two decimals; downloads retain the
        source precision.
      </p>
      <div
        class="table-scroll"
        tabindex="0"
        role="region"
        aria-label="Illustration source observations table"
      >
        <table>
          <caption>
            Selected source observations
          </caption>
          <thead>
            <tr>
              <th>Observation</th>
              <th>Stuck-valve scenario</th>
              <th>Baseline</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <th>Supply temperature</th>
              <td>
                {{ temperatureText(fault[sample].supply_temperature_C) }}
              </td>
              <td>
                {{ temperatureText(baseline[sample].supply_temperature_C) }}
              </td>
            </tr>
            <tr>
              <th>Supply target</th>
              <td>
                {{ temperatureText(fault[sample].supply_setpoint_C) }}
              </td>
              <td>
                {{ temperatureText(baseline[sample].supply_setpoint_C) }}
              </td>
            </tr>
            <tr>
              <th>Cooling command</th>
              <td>{{ fault[sample].cooling_command_percent.toFixed(2) }}%</td>
              <td>
                {{ baseline[sample].cooling_command_percent.toFixed(2) }}%
              </td>
            </tr>
            <tr>
              <th>Valve position</th>
              <td>{{ fault[sample].cooling_feedback_percent.toFixed(2) }}%</td>
              <td>
                {{ baseline[sample].cooling_feedback_percent.toFixed(2) }}%
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </template>
    <p v-else role="status">Loading packaged observations…</p>
    <h3>Source, changes and downloads</h3>
    <p>
      Lawrence Berkeley National Laboratory / Pacific Northwest National
      Laboratory, LBNL FDD Data Sets,
      <a href="https://doi.org/10.25984/1881324">DOI 10.25984/1881324</a>,
      <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. The
      inventory prints a different DOI; the discrepancy is retained in the
      provenance. Changes: cropped rows, selected channels, relative
      source-clock axis and explicit Fahrenheit-to-Celsius / fraction-to-percent
      conversions. Raw cropped rows are also retained.
    </p>
    <ul>
      <li
        v-for="name in [
          'fault-raw-source-slice.csv',
          'baseline-raw-source-slice.csv',
          'fault-plot-observations.csv',
          'baseline-plot-observations.csv',
          'manifest.json',
          'condition-inventory.md',
        ]"
        :key="name"
      >
        <a :href="base + name" download>{{ name }}</a>
      </li>
    </ul>
    <p>
      The complete selected annual member is CRC-checked and SHA256-pinned; its
      exported position is exactly 0.25 on every row. Other sensor-bias files
      have unresolved integrity/identity issues and are not used to establish
      this illustration.
    </p>
  </section>
</template>

<style scoped lang="scss">
table {
  min-width: 560px;
}
th,
td {
  white-space: nowrap;
}
</style>
