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
import { scalar } from "../lib/playground/csv";
import {
  Engine,
  type RuleOutput,
  type ScreeningSourceSummary,
} from "../lib/runtime";
import type { Rule } from "../lib/generated/cards";
import SourceScreeningSummary from "./SourceScreeningSummary.vue";
import SourceExecutionView from "./SourceExecutionView.vue";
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
const isSource = computed(() => "profile" in props.rule.pipeline);
const isScreening = computed(() => "sourceScreening" in props.rule.pipeline);
const screeningBinding = computed(() =>
  "screeningBinding" in vector.value.case
    ? vector.value.case.screeningBinding
    : undefined,
);
const isApar = computed(() => "apar" in props.rule.pipeline);
const aparBinding = computed(() =>
  "aparBinding" in vector.value.case
    ? vector.value.case.aparBinding
    : undefined,
);
const exactClock = computed(
  () => isSource.value || isApar.value || isScreening.value,
);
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
  const value = exactClock.value ? scalar(raw) : Number(raw);
  return Number.isFinite(value) ? value : null;
}
const params = ref<Record<string, number>>({
  ...Object.fromEntries(
    (isSource.value || isScreening.value ? [] : props.rule.parameters).map(
      (parameter) => [parameter.name, parameter.default],
    ),
  ),
  ...vector.value?.case.params,
  ...((isSource.value || isScreening.value) &&
  vector.value?.case.pollSeconds != null
    ? { pollSeconds: vector.value.case.pollSeconds }
    : {}),
});
// Inputs are immutable per example: parse once, not on each parameter change.
const roleNames = computed(() =>
  (isSource.value || isScreening.value
    ? [...toRaw(props.rule).roles.required, ...toRaw(props.rule).roles.optional]
    : toRaw(props.rule).roles.required
  ).map((role) => role.name),
);
const input = computed(() => {
  const rows = vector.value.input;
  return {
    timestamps: exactClock.value
      ? new Float64Array()
      : Float64Array.from(rows, (row) => Date.parse(row.timestamp_utc) / 1000),
    ...(exactClock.value
      ? {
          timestampsUtc: rows.map((row) => row.timestamp_utc),
          ...(rows.some((row) => "equipment_id" in row)
            ? { equipmentIds: rows.map((row) => row.equipment_id) }
            : {}),
        }
      : {}),
    columns: Object.fromEntries(
      roleNames.value
        .filter(
          (name) =>
            !isScreening.value || vector.value.input.some((row) => name in row),
        )
        .map((name) => [
          name,
          Float64Array.from(rows, (row) =>
            exactClock.value
              ? scalar(row[name] ?? "")
              : row[name] === ""
                ? NaN
                : Number(row[name]),
          ),
        ]),
    ),
  };
});
// Worker results are immutable snapshots; avoid wrapping nested output objects.
const result = shallowRef<RuleOutput | null>(null);
const screeningSummary = computed(
  () => (result.value?.sourceSummary ?? null) as ScreeningSourceSummary | null,
);
const error = ref("");
const elapsed = ref(0);
const sample = ref(0);
let engine: Engine;
let revision = 0;
async function evaluate() {
  const current = ++revision;
  try {
    const start = performance.now();
    const output = await engine.run(
      props.rule.id,
      input.value,
      {
        ...params.value,
      },
      isApar.value ? structuredClone(toRaw(aparBinding.value)) : undefined,
      isScreening.value
        ? structuredClone(toRaw(screeningBinding.value))
        : undefined,
    );
    if (current === revision) {
      result.value = output;
      elapsed.value = performance.now() - start;
      error.value = "";
    }
  } catch (failure) {
    if (current === revision) {
      error.value = String(failure);
      if (isScreening.value) result.value = null;
    }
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
      (isSource.value || isScreening.value ? [] : props.rule.parameters).map(
        (parameter) => [parameter.name, parameter.default],
      ),
    ),
    ...vector.value.case.params,
    ...((isSource.value || isScreening.value) &&
    vector.value.case.pollSeconds != null
      ? { pollSeconds: vector.value.case.pollSeconds }
      : {}),
  };
  sample.value = 0;
  result.value = null;
  void evaluate();
});
function diagnosticUnit(name: string): string {
  if (isApar.value) {
    if (name.endsWith("ElapsedSeconds")) return "s";
    if (name.startsWith("averaged") && name.includes("Temperature"))
      return "°C";
    if (name === "transitionCount") return "count";
    return "1";
  }
  if (!isSource.value) return diagnosticUnits[name] || "";
  const operand = name.startsWith("effective.")
    ? "wire." + name.slice(10)
    : name;
  return (
    props.rule.sourceProfile?.operands.find((item) => item.id === operand)
      ?.unit || (["heldSeconds", "clockHeldSeconds"].includes(name) ? "s" : "1")
  );
}
const displayGap = computed(() =>
  isApar.value
    ? 60
    : isScreening.value
      ? 3600
      : isSource.value
        ? (result.value?.sourceExecution?.fixedSourceLiterals
            .clockMaxGapSeconds ?? 3600)
        : params.value.maxGapSeconds,
);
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
    <details v-if="isScreening">
      <summary>Qualified Source screening example binding</summary>
      <p>
        This authored example explicitly supplies equipment identity, canonical
        role bindings and proof provenance. It does not establish those
        qualifications for your equipment.
      </p>
      <pre>{{ JSON.stringify(screeningBinding, null, 2) }}</pre>
    </details>
    <details v-if="isApar">
      <summary>Qualified APAR example binding</summary>
      <p>
        This authored example supplies one hardware identity and qualified
        operating modes. Its classifier tolerances must match the parameters. A
        mode cannot replace missing actuator evidence. These bindings describe
        the example, not your equipment.
      </p>
      <pre>{{ JSON.stringify(aparBinding, null, 2) }}</pre>
    </details>
    <div v-for="parameter in rule.parameters" :key="parameter.name">
      <label :for="parameter.name"
        >{{ parameter.name }}: {{ params[parameter.name] ?? parameter.default }}
        {{ parameter.unit }}</label
      ><input
        :id="parameter.name"
        :value="params[parameter.name] ?? parameter.default"
        :type="isApar || isScreening ? 'number' : 'range'"
        :min="parameter.min ?? undefined"
        :max="parameter.max ?? undefined"
        :step="
          isApar || isScreening ? 'any' : parameter.unit === '1' ? 0.01 : 1
        "
        @input="
          params[parameter.name] = Number(
            ($event.target as HTMLInputElement).value,
          );
          evaluate();
        "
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
        {{ result.summary.activeSeconds }}
        {{
          isSource || isScreening
            ? "source-active"
            : isApar
              ? "occupied applicable or unknown-context"
              : "running"
        }}
        seconds.<span v-if="result.summary.reason">
          Assessment reason:
          {{ result.summary.reason.replaceAll("_", " ") }}.</span
        ><span v-if="result.summary.reason === 'insufficient_coverage'">
          The coverage floor withholds summary fault time while preserving the
          sample bands.</span
        >
      </p>
      <SourceScreeningSummary
        v-if="isScreening && result.profileId"
        :profile-id="result.profileId"
        :summary="screeningSummary"
        :binding="screeningBinding"
      />
      <SourceExecutionView
        v-if="result.profileId && result.sourceExecution"
        :profile-id="result.profileId"
        :execution="result.sourceExecution"
        :summary="result.sourceSummary ?? null"
        :sample="sample"
      />
      <p v-if="isScreening">
        This batch screen labels original rows retrospectively from forward
        holds. Only SAT deviation has a startup row bank. False CASE results can
        include missing inputs. Plotting requires unique absolute Float64
        coordinates after exact native validation; the direct evaluate_exact API
        and exact CLI retain the broader UTC-microsecond domain.
      </p>
      <p v-if="isSource">
        This retrospective batch profile labels original rows using their
        completed forward hold. False is a source CASE or confirmation outcome;
        it does not establish healthy inputs. The native summary applies
        separate suppression. Browser clocks use the explicitly validated unique
        Float64 microsecond subset; native UTC-text/exact-microsecond APIs have
        a broader clock domain.
      </p>
      <template v-if="vector.input.length">
        <TrendChart
          :rows="vector.input"
          :roles="roleNames"
          :timeline="result.timeline"
          :sample="sample"
          :max-gap="displayGap"
          :coordinates="exactClock ? result.timeline.timestamps : undefined"
          :cadence-seconds="isApar ? 60 : undefined"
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
                :data-diagnostic-unit="diagnosticUnit(name)"
              >
                <td>{{ name }}</td>
                <td>
                  {{
                    Number.isFinite(values[sample])
                      ? `${values[sample]}${diagnosticUnit(name) && diagnosticUnit(name) !== "1" ? ` ${diagnosticUnit(name)}` : ""}`
                      : isSource
                        ? "not available / not evaluated"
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
