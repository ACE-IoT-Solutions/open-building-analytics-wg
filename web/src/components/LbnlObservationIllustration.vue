<script setup lang="ts">
import { computed, onMounted, ref, shallowRef } from "vue";
import ObservationChart from "./ObservationChart.vue";
import type {
  ObservationIllustration,
  IllustrationColumn,
} from "../lib/lbnl-illustrations";
const props = defineProps<{
  illustration: ObservationIllustration;
  imperial: boolean;
}>();
type Observation = Record<string, number | string>;
const fault = shallowRef<Observation[]>([]);
const baseline = shallowRef<Observation[]>([]);
const error = ref("");
const sample = ref(0);
const base = computed(
  () => `./datasets/lbnl-sdahu-extended/${props.illustration.id}/`,
);
const unit = computed(() => (props.imperial ? "°F" : "°C"));
const numeric = (row: Observation, key: string) => Number(row[key]);
const temperature = (value: number) =>
  props.imperial ? value * 1.8 + 32 : value;
const text = (row: Observation, column: IllustrationColumn) => {
  const value = numeric(row, column.key);
  if (column.unit === "temperature")
    return `${temperature(value).toFixed(2)} ${unit.value}`;
  return column.unit === "percent" ? `${value.toFixed(2)}%` : value.toFixed(0);
};
const times = computed(() =>
  fault.value.map((row) => numeric(row, "elapsed_seconds")),
);
const temperatureSeries = computed(() => [
  {
    label: "Scenario supply temperature",
    values: fault.value.map((row) =>
      temperature(numeric(row, "supply_temperature_C")),
    ),
  },
  {
    label: "Scenario mixed-air temperature",
    values: fault.value.map((row) =>
      temperature(numeric(row, "mixed_temperature_C")),
    ),
  },
  {
    label: "Baseline supply temperature",
    values: baseline.value.map((row) =>
      temperature(numeric(row, "supply_temperature_C")),
    ),
  },
  {
    label: "Scenario outdoor temperature",
    values: fault.value.map((row) =>
      temperature(numeric(row, "outdoor_temperature_C")),
    ),
  },
]);
const actuatorSeries = computed(() => {
  const prefix = props.illustration.actuator;
  return [
    {
      label: "Scenario command",
      values: fault.value.map((row) =>
        numeric(row, `${prefix}_command_percent`),
      ),
    },
    {
      label: "Scenario position",
      values: fault.value.map((row) =>
        numeric(row, `${prefix}_feedback_percent`),
      ),
    },
    {
      label: "Baseline position",
      values: baseline.value.map((row) =>
        numeric(row, `${prefix}_feedback_percent`),
      ),
    },
  ];
});
async function read(name: string): Promise<Observation[]> {
  const response = await fetch(base.value + name);
  if (!response.ok)
    throw new Error(`Illustration data unavailable (${response.status})`);
  // Checked packaged crops have an unquoted header and finite numeric channels.
  const [header, ...lines] = (await response.text()).trim().split(/\r?\n/);
  const keys = header.split(",");
  return lines.map((line) =>
    Object.fromEntries(
      line
        .split(",")
        .map((value, index) => [keys[index], index ? Number(value) : value]),
    ),
  );
}
onMounted(async () => {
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
  <section class="dataset-illustration">
    <h2>{{ illustration.title }}</h2>
    <p>{{ illustration.pattern }}</p>
    <p>
      <strong
        >Illustration only; no complete
        {{ illustration.condition }} assessment.</strong
      >
      {{ illustration.limits }}
    </p>
    <p>
      240 one-minute observations span source clock
      {{ illustration.clock }} (239 elapsed minutes). Source times have no
      declared UTC offset. This window was selected after inspection, not as a
      blind benchmark or threshold calibration. No raw/confirmed bands or fault
      duration are calculated.
    </p>
    <p v-if="error" role="alert">{{ error }}</p>
    <template v-else-if="fault.length">
      <ObservationChart
        title="Published air temperatures"
        :unit="unit"
        :times="times"
        :series="temperatureSeries"
        :sample="sample"
      />
      <ObservationChart
        title="Actuator command and actual position"
        unit="%"
        :times="times"
        :series="actuatorSeries"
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
        Displayed values are rounded to two decimals; downloads retain source
        precision. Baseline and scenario are paired on literal source-clock
        strings, not inferred UTC.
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
              <th>Injected scenario</th>
              <th>Baseline</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="column in illustration.columns" :key="column.key">
              <th>{{ column.label }}</th>
              <td>{{ text(fault[sample], column) }}</td>
              <td>{{ text(baseline[sample], column) }}</td>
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
      <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>.
      These are EnergyPlus–Modelica simulation observations, separate from
      hand-derived conformance examples. The inventory's different printed DOI
      remains in the provenance. Changes: cropped rows, selected channels,
      relative source-clock axis and documented Fahrenheit-to-Celsius /
      fraction-to-percent conversions only.
    </p>
    <ul>
      <li
        v-for="name in [
          'fault-raw-source-slice.csv',
          'baseline-raw-source-slice.csv',
          'fault-plot-observations.csv',
          'baseline-plot-observations.csv',
          'manifest.json',
        ]"
        :key="name"
      >
        <a :href="base + name" download>{{ name }}</a>
      </li>
    </ul>
    <p>
      Each complete annual source member is CRC-checked and SHA256-pinned in the
      manifest; no whole-archive hash is claimed. Command and feedback remain
      separate. Published MAT/SAT are not qualified coil-reference aliases. No
      UTC, diagnostic state, fan rise, flow target or native output is
      manufactured.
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
