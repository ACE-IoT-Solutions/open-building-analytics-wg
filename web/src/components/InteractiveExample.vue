<script setup lang="ts">
import {
  computed,
  onMounted,
  onUnmounted,
  ref,
  shallowRef,
  toRaw,
  watch,
} from "vue";
import { Engine, type RuleOutput } from "../lib/runtime";
import type { CanonicalRule as Rule } from "../lib/content";
import TrendChart from "./TrendChart.vue";
import UnitValue from "./UnitValue.vue";
const props = defineProps<{ rule: Rule; imperial?: boolean }>();
// Presentation bindings only: every numeric operand comes directly from the native worker.
const diagnosticRoles: Record<string, string> = {
  averagedSupplyAirTemperature: "discharge_air_temperature",
  averagedMixedAirTemperature: "mixed_air_temperature",
  averagedReturnAirTemperature: "return_air_temperature",
  averagedOutdoorAirTemperature: "outdoor_air_temperature_reference",
  averagedCoolingCoilEnteringAirTemperatureReference:
    "cooling_coil_entering_air_temperature_reference",
  averagedCoolingCoilLeavingAirTemperatureReference:
    "cooling_coil_leaving_air_temperature_reference",
  averagedHeatingCoilEnteringAirTemperatureReference:
    "heating_coil_entering_air_temperature_reference",
  averagedHeatingCoilLeavingAirTemperatureReference:
    "heating_coil_leaving_air_temperature_reference",
};
// Units describe native diagnostic outputs; no value or eligibility is computed here.
const diagnosticUnits: Record<string, string> = {
  averagedCoolingCoilEnteringAirTemperatureReference: "°C",
  averagedCoolingCoilLeavingAirTemperatureReference: "°C",
  averagedHeatingCoilEnteringAirTemperatureReference: "°C",
  averagedHeatingCoilLeavingAirTemperatureReference: "°C",
  temperatureSeparation: "K",
  estimatedOutdoorAirFraction: "%",
  minimumOutdoorAirFraction: "%",
  inputEligibility: "1",
};
const selectedCase = ref(props.rule.workedExample);
const vector = computed(
  () =>
    toRaw(props.rule).vectors.find(
      (item) => item.case.id === selectedCase.value,
    ) || toRaw(props.rule).vectors[0],
);
function currentRoleValue(role: string): number | null {
  const raw = vector.value.input[sample.value]?.[role];
  if (!raw?.trim()) return null;
  const value = Number(raw);
  return Number.isFinite(value) ? value : null;
}
const params = ref<Record<string, number>>({
  ...Object.fromEntries(
    props.rule.parameters.map((parameter) => [
      parameter.name,
      parameter.default,
    ]),
  ),
  ...vector.value?.case.params,
});
// Inputs are immutable per example: parse once, not on each parameter change.
const roleNames = computed(() =>
  toRaw(props.rule).roles.required.map((role) => role.name),
);
const input = computed(() => {
  const rows = vector.value.input;
  return {
    timestamps: Float64Array.from(
      rows,
      (row) => Date.parse(row.timestamp_utc) / 1000,
    ),
    columns: Object.fromEntries(
      roleNames.value.map((name) => [
        name,
        Float64Array.from(rows, (row) =>
          row[name] === "" ? NaN : Number(row[name]),
        ),
      ]),
    ),
  };
});
// Worker results are immutable snapshots; avoid wrapping nested output objects.
const result = shallowRef<RuleOutput | null>(null);
const error = ref("");
const elapsed = ref(0);
const sample = ref(0);
let engine: Engine;
let revision = 0;
async function evaluate() {
  const current = ++revision;
  try {
    const start = performance.now();
    const output = await engine.run(props.rule.id, input.value, {
      ...params.value,
    });
    if (current === revision) {
      result.value = output;
      elapsed.value = performance.now() - start;
      error.value = "";
    }
  } catch (failure) {
    if (current === revision) error.value = String(failure);
  }
}
onMounted(() => {
  engine = new Engine();
  void evaluate();
});
onUnmounted(() => engine?.close());
watch(selectedCase, () => {
  params.value = {
    ...Object.fromEntries(
      props.rule.parameters.map((parameter) => [
        parameter.name,
        parameter.default,
      ]),
    ),
    ...vector.value.case.params,
  };
  sample.value = 0;
  result.value = null;
  void evaluate();
});
</script>
<template>
  <section class="panel">
    <h2>Try the rule</h2>
    <label
      >Example
      <select v-model="selectedCase">
        <option
          v-for="item in rule.vectors"
          :key="item.case.id"
          :value="item.case.id"
        >
          {{ item.case.title }}
        </option>
      </select></label
    >
    <p>
      Adjust a parameter to evaluate the worked-example inputs locally in the
      Rust worker.
    </p>
    <p>
      Each example starts with its stated parameter overrides. The table below
      lists the card defaults.
    </p>
    <div v-for="parameter in rule.parameters" :key="parameter.name">
      <label :for="parameter.name"
        >{{ parameter.name }}: {{ params[parameter.name] ?? parameter.default }}
        {{ parameter.unit }}</label
      ><input
        :id="parameter.name"
        v-model.number="params[parameter.name]"
        type="range"
        :min="parameter.min"
        :max="parameter.max"
        :step="parameter.unit === '1' ? 0.01 : 1"
        @input="evaluate"
      />
    </div>
    <p v-if="error" role="alert">
      {{ error }}
    </p>
    <template v-if="result">
      <p role="status">
        {{ result.summary.status }} · {{ result.summary.faultSeconds }} fault
        seconds · {{ elapsed.toFixed(2) }} ms including worker transfer
      </p>
      <p>
        Covered {{ result.summary.coveredSeconds }} of
        {{ result.summary.activeSeconds }} running seconds.<span
          v-if="result.summary.reason"
        >
          Assessment reason:
          {{ result.summary.reason.replaceAll("_", " ") }}.</span
        ><span v-if="result.summary.reason === 'insufficient_coverage'">
          The coverage floor withholds summary fault time while preserving the
          sample bands.</span
        >
      </p>
      <template v-if="vector.input.length">
        <TrendChart
          :rows="vector.input"
          :roles="roleNames"
          :timeline="result.timeline"
          :sample="sample"
          :max-gap="params.maxGapSeconds"
        />
        <label
          >Inspect sample
          <input
            v-model.number="sample"
            type="range"
            min="0"
            :max="vector.input.length - 1"
        /></label>
        <p>
          {{ vector.input[sample]?.timestamp_utc }} · raw
          {{ result.raw[sample] < 0 ? "unknown" : Boolean(result.raw[sample]) }}
          · confirmed
          {{
            result.confirmed[sample] < 0
              ? "unknown"
              : Boolean(result.confirmed[sample])
          }}
        </p>
        <div class="table-scroll">
          <table>
            <caption>
              Actual inputs and processed operands at the selected sample
            </caption>
            <thead>
              <tr>
                <th>Quantity</th>
                <th>Value</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="role in rule.roles.required"
                :key="role.name"
                :data-input-role="role.name"
              >
                <td>{{ role.name }}</td>
                <td>
                  <UnitValue
                    v-if="
                      role.unit === 'm³/s' &&
                      currentRoleValue(role.name) !== null
                    "
                    :value="currentRoleValue(role.name)!"
                    :unit="role.unit"
                    :imperial="imperial"
                  />
                  <template v-else>{{
                    [
                      vector.input[sample]?.[role.name] || "unknown",
                      role.unit === "1" ? "" : role.unit,
                    ]
                      .filter(Boolean)
                      .join(" ")
                  }}</template>
                </td>
              </tr>
              <tr
                v-for="(values, name) in result.diagnostics"
                :key="name"
                :data-diagnostic="name"
                :data-operand-role="diagnosticRoles[name]"
                :data-diagnostic-unit="diagnosticUnits[name]"
              >
                <td>{{ name }}</td>
                <td>
                  {{
                    Number.isFinite(values[sample])
                      ? `${values[sample]}${diagnosticUnits[name] && diagnosticUnits[name] !== "1" ? ` ${diagnosticUnits[name]}` : ""}`
                      : "unknown / window warmup"
                  }}
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </template>
      <p v-else>No observations in this example.</p>
    </template>
  </section>
</template>
