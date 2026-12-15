<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref, shallowRef } from "vue";
import ObservationChart from "./ObservationChart.vue";
import manifest from "../../public/datasets/lbnl-fpu/manifest.json";
const props = defineProps<{ imperial: boolean }>();
interface Observation {
  source_timestamp_unqualified: string;
  elapsed_seconds: number;
  zone_temperature_C: number;
  zone_heating_target_C: number;
  zone_cooling_target_C: number;
  primary_airflow_m3_s: number;
  primary_airflow_target_m3_s: number;
  discharge_airflow_m3_s: number;
  reheat_command_percent: number;
  reheat_feedback_percent: number;
  terminal_discharge_temperature_C: number;
  published_terminal_fan_status: number;
  published_system_mode: number;
}
const base = "./datasets/lbnl-fpu/";
const numericFields = [
  "elapsed_seconds",
  "zone_temperature_C",
  "zone_heating_target_C",
  "zone_cooling_target_C",
  "primary_airflow_m3_s",
  "primary_airflow_target_m3_s",
  "discharge_airflow_m3_s",
  "reheat_command_percent",
  "reheat_feedback_percent",
  "terminal_discharge_temperature_C",
  "published_terminal_fan_status",
  "published_system_mode",
] as const;
const rows = shallowRef<Observation[]>([]);
const sample = ref(0);
const error = ref("");
const selected = computed(() => rows.value[sample.value]);
const times = computed(() => rows.value.map((row) => row.elapsed_seconds));
const unit = computed(() => (props.imperial ? "°F" : "°C"));
const temperature = (value: number) =>
  props.imperial ? value * 1.8 + 32 : value;
const temperatures = computed(() => [
  {
    label: "Published west-zone temperature",
    values: rows.value.map((row) => temperature(row.zone_temperature_C)),
  },
  {
    label: "Published heating target",
    values: rows.value.map((row) => temperature(row.zone_heating_target_C)),
  },
  {
    label: "Published cooling target",
    values: rows.value.map((row) => temperature(row.zone_cooling_target_C)),
  },
]);
const flows = computed(() => [
  {
    label: "Primary airflow",
    values: rows.value.map((row) => row.primary_airflow_m3_s),
  },
  {
    label: "Primary active target",
    values: rows.value.map((row) => row.primary_airflow_target_m3_s),
  },
  {
    label: "Discharge total airflow",
    values: rows.value.map((row) => row.discharge_airflow_m3_s),
  },
]);
const controller = new AbortController();
onUnmounted(() => controller.abort());
onMounted(async () => {
  try {
    const response = await fetch(base + "observations.json", {
      signal: controller.signal,
    });
    if (!response.ok)
      throw new Error(`FPU illustration unavailable (${response.status})`);
    const bytes = await response.arrayBuffer();
    const hash = [
      ...new Uint8Array(await crypto.subtle.digest("SHA-256", bytes)),
    ]
      .map((value) => value.toString(16).padStart(2, "0"))
      .join("");
    if (hash !== manifest.files["observations.json"].sha256)
      throw new Error("FPU illustration integrity check failed");
    const loaded: unknown = JSON.parse(
      new TextDecoder("utf-8", { fatal: true }).decode(bytes),
    );
    if (
      !Array.isArray(loaded) ||
      loaded.length !== 240 ||
      loaded.some(
        (row) =>
          typeof row !== "object" ||
          row === null ||
          typeof row.source_timestamp_unqualified !== "string" ||
          numericFields.some(
            (key) => typeof row[key] !== "number" || !Number.isFinite(row[key]),
          ),
      )
    )
      throw new Error("FPU illustration shape is invalid");
    if (!controller.signal.aborted) rows.value = loaded as Observation[];
  } catch (failure) {
    if (!controller.signal.aborted) error.value = String(failure);
  }
});
</script>
<template>
  <section class="fpu-illustration">
    <h3>Published parallel fan-powered simulation observations</h3>
    <p>
      This is an observational crop from a different terminal topology, not a
      VPACC assessment or commissioned baseline. The published fault-free
      filename is scenario metadata, not a healthy verdict from these rules.
    </p>
    <p>
      Source clock labels have no qualified time zone. No UTC, occupied truth,
      entering-air sensor, calibration or fault series is inferred. Primary and
      discharge flow remain distinct; system mode and fan status are not
      occupancy.
    </p>
    <p v-if="error" role="alert">{{ error }}</p>
    <p v-else-if="!rows.length" role="status">
      Loading the source-pinned observation crop…
    </p>
    <template v-else>
      <label for="fpu-observation">Inspect published observation</label>
      <input
        id="fpu-observation"
        v-model.number="sample"
        type="range"
        min="0"
        :max="rows.length - 1"
      />
      <p>
        {{ rows.length }} source observations · selected label
        {{ selected.source_timestamp_unqualified }}
      </p>
      <ObservationChart
        title="West-zone temperature and published targets"
        :unit="unit"
        :times="times"
        :series="temperatures"
        :sample="sample"
      />
      <ObservationChart
        title="Primary and discharge flow are different quantities"
        unit="m³/s"
        :times="times"
        :series="flows"
        :sample="sample"
      />
      <table>
        <caption>
          Selected source context; no VPACC verdict
        </caption>
        <tbody>
          <tr>
            <th>Reheat command</th>
            <td>{{ selected.reheat_command_percent.toFixed(2) }}%</td>
          </tr>
          <tr>
            <th>Reheat position feedback</th>
            <td>{{ selected.reheat_feedback_percent.toFixed(2) }}%</td>
          </tr>
          <tr>
            <th>Published terminal fan status</th>
            <td>
              {{ selected.published_terminal_fan_status }} (not occupancy)
            </td>
          </tr>
          <tr>
            <th>Published system mode</th>
            <td>
              {{ selected.published_system_mode }} (not terminal occupied truth)
            </td>
          </tr>
        </tbody>
      </table>
    </template>
    <p>
      <a :href="base + 'raw.csv'" download>Exact raw source crop</a> ·
      <a :href="base + 'observations.csv'" download>SI observations</a> ·
      <a :href="base + 'manifest.json'" download
        >Source and conversion manifest</a
      >
    </p>
    <p>
      Lawrence Berkeley National Laboratory and Drexel University, LBNL FDD Data
      Sets (2022),
      <a href="https://doi.org/10.25984/1881324">DOI 10.25984/1881324</a>.
      <a href="https://creativecommons.org/licenses/by/4.0/">CC-BY-4.0</a>; crop
      selection and explicit SI conversions are the only data changes.
    </p>
    <details>
      <summary>Exact selected member identity</summary>
      <code>{{ manifest.source.memberSha256 }}</code>
    </details>
  </section>
</template>
<style scoped lang="scss">
.fpu-illustration {
  input {
    display: block;
    width: min(100%, 38rem);
  }
  code {
    overflow-wrap: anywhere;
  }
}
</style>
