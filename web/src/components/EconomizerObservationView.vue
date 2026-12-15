<script setup lang="ts">
import { computed, onUnmounted, ref, shallowRef, watch } from "vue";
import type { Rule } from "../lib/content";
import type { EconomizerEngine } from "../lib/economizer/runtime";
import type { Observation, Snapshot } from "../lib/economizer/protocol";
import { displayValue, inputGeometry } from "../lib/economizer/geometry";
type InputRow = Omit<Observation, "raw" | "confirmed">;
const props = defineProps<{
  rule: Rule;
  engine: EconomizerEngine;
  snapshot?: Snapshot;
  index: number;
  inputVersion: number;
}>();
const emit = defineEmits<{ "update:index": [value: number] }>();
// Pure caller inputs may persist across parameter edits; native outcomes never do.
const inputs = shallowRef<InputRow[]>([]),
  marks = shallowRef<[boolean, boolean][]>([]);
const count = ref(0),
  columns = shallowRef<string[]>([]),
  column = ref(""),
  error = ref(""),
  marksToken = ref("");
const selected = computed(
  () => inputs.value[props.index - (inputs.value[0]?.index ?? 0)],
);
const ready = computed(
  () =>
    !!props.snapshot &&
    marksToken.value === props.snapshot.token &&
    marks.value.length === inputs.value.length &&
    !!selected.value,
);
const geometry = computed(() => inputGeometry(inputs.value, column.value));
const unit = computed(
  () =>
    [...props.rule.roles.required, ...props.rule.roles.optional].find(
      (role) => role.name === column.value,
    )?.unit || "unit not declared",
);
let sequence = 0,
  sourceVersion = -1,
  start = -1;
watch(
  () => [props.snapshot?.token, props.index, props.inputVersion],
  async () => {
    const current = ++sequence;
    marks.value = [];
    marksToken.value = "";
    error.value = "";
    if (sourceVersion !== props.inputVersion) {
      sourceVersion = props.inputVersion;
      inputs.value = [];
      count.value = 0;
      columns.value = [];
      start = -1;
    }
    const snapshot = props.snapshot;
    if (!snapshot) return;
    count.value = snapshot.count;
    columns.value = snapshot.inputColumns;
    if (!columns.value.includes(column.value))
      column.value =
        columns.value.find((name) =>
          [...props.rule.roles.required, ...props.rule.roles.optional].some(
            (role) => role.name === name && role.unit === "°C",
          ),
        ) ||
        columns.value[0] ||
        "";
    if (!snapshot.count) return;
    if (
      !Number.isSafeInteger(props.index) ||
      props.index < 0 ||
      props.index >= snapshot.count
    ) {
      error.value = "Choose an existing original observation index.";
      return;
    }
    const requestedStart = Math.max(
      0,
      Math.min(props.index - 99, snapshot.count - 200),
    );
    try {
      const rows =
        snapshot.view?.start === requestedStart
          ? snapshot.view.rows
          : await props.engine.window(snapshot.token, requestedStart, 200);
      if (current !== sequence) return;
      if (start !== requestedStart || inputs.value.length !== rows.length) {
        inputs.value = rows.map((point) => ({
          index: point.index,
          timestamp: point.timestamp,
          values: point.values,
          ...(point.equipmentId === undefined
            ? {}
            : { equipmentId: point.equipmentId }),
        }));
        start = requestedStart;
      }
      marks.value = rows.map((point) => [point.raw, point.confirmed]);
      marksToken.value = snapshot.token;
    } catch (failure) {
      if (current === sequence) error.value = String(failure);
    }
  },
  { immediate: true },
);
onUnmounted(() => {
  sequence++;
  marks.value = [];
  inputs.value = [];
});
function scrub(event: Event) {
  emit("update:index", Number((event.target as HTMLInputElement).value));
}
</script>
<template>
  <section
    v-show="snapshot || inputs.length"
    aria-label="Observation-index native result view"
    :data-view-index="ready ? selected?.index : undefined"
    :data-token="ready ? snapshot?.token : undefined"
  >
    <h4>Observation-index input trend and native marks</h4>
    <p>
      Evenly spaced original observations, not a duration axis. At most 200
      consecutive rows are displayed. Missing inputs break the line; no
      interpolation or held-time bands are added. Exact duration summaries above
      come only from the native batch.
    </p>
    <p>
      A plotted column may be unmapped; only the explicit native binding
      determines operands. Only caller history columns are charted. Effective
      weather and native as-of/MAX weather association are not returned by this
      five-field API and are not reconstructed here. Native outcomes still use
      the complete qualified passive sidecar.
    </p>
    <template v-if="count">
      <label
        >Caller history column<select v-model="column">
          <option v-for="name in columns" :key="name" :value="name">
            {{ name }}
          </option>
        </select></label
      >
      <p>
        {{ column }} · {{ unit }} · display scaled to the visible finite values
        and zero
      </p>
      <label
        >Observation scrubber<input
          type="range"
          min="0"
          :max="count - 1"
          step="1"
          :value="index"
          @input="scrub"
      /></label>
      <label
        >Original observation index (zero based)<input
          type="number"
          min="0"
          :max="count - 1"
          step="1"
          :value="index"
          @input="scrub"
      /></label>
      <p v-if="error" role="alert">{{ error }}</p>
      <p v-else-if="!ready" role="status">
        Native marks are invalidated until the complete current evaluation is
        ready. Original caller inputs remain visible.
      </p>
      <p>
        On narrow screens, scroll the chart horizontally. Keyboard users can
        focus the chart and use arrow keys.
      </p>
      <div
        v-if="inputs.length"
        class="chart-scroll"
        role="region"
        aria-label="Scrollable observation-index chart"
        tabindex="0"
      >
        <svg
          viewBox="0 0 800 250"
          role="img"
          aria-label="Observation-index input trend with native raw and confirmed per-row marks"
          :data-count="inputs.length"
        >
          <title>Evenly spaced observation-index view</title>
          <desc>
            Caller history values with gaps for missing data, followed by
            individual native raw and confirmed Boolean marks. This is not a
            duration plot or a health certificate.
          </desc>
          <g v-memo="[inputs, column]">
            <path
              v-for="(path, offset) in geometry.paths"
              :key="`path-${offset}`"
              :d="path"
              fill="none"
              stroke="currentColor"
              stroke-width="1.5"
              data-input-segment
            />
            <circle
              v-for="dot in geometry.dots"
              :key="`input-${dot.index}`"
              :cx="dot.x"
              :cy="dot.y"
              r="2"
              fill="currentColor"
              :data-input-index="dot.index"
            />
          </g>
          <text x="8" y="185">raw</text>
          <text x="8" y="215">confirmed</text>
          <g :visibility="ready ? undefined : 'hidden'">
            <template v-for="(point, offset) in inputs" :key="point.index">
              <circle
                :cx="geometry.x(offset)"
                cy="180"
                r="3"
                :fill="marks[offset]?.[0] ? '#ad4515' : '#9aa7aa'"
                :data-raw-index="ready ? point.index : undefined"
                :data-value="ready ? String(marks[offset]?.[0]) : undefined"
              />
              <circle
                :cx="geometry.x(offset)"
                cy="210"
                r="3"
                :fill="marks[offset]?.[1] ? '#ad4515' : '#9aa7aa'"
                :data-confirmed-index="ready ? point.index : undefined"
                :data-value="ready ? String(marks[offset]?.[1]) : undefined"
              />
            </template>
          </g>
          <text :x="geometry.x(0)" y="245">{{ inputs[0]?.index }}</text>
          <text :x="geometry.x(inputs.length - 1)" y="245" text-anchor="end">
            {{ inputs.at(-1)?.index }} (index)
          </text>
        </svg>
      </div>
      <p>
        Orange marks mean native true; gray marks mean native false. False CASE
        results can reflect missing operands and do not certify healthy
        equipment.
      </p>
      <template v-if="selected">
        <p>
          Original clock:
          <code data-original-clock>{{
            displayValue(selected.timestamp)
          }}</code><template v-if="selected.equipmentId !== undefined">
            · equipment <code>{{ selected.equipmentId }}</code></template
          >
        </p>
        <table v-if="ready">
          <caption>
            Selected native observation
          </caption>
          <thead>
            <tr>
              <th>Index</th>
              <th>raw</th>
              <th>confirmed</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td>{{ selected.index }}</td>
              <td>{{ marks[index - inputs[0].index]?.[0] }}</td>
              <td>{{ marks[index - inputs[0].index]?.[1] }}</td>
            </tr>
          </tbody>
        </table>
        <div
          class="table-scroll"
          role="region"
          aria-label="Original admitted history inputs"
          tabindex="0"
        >
          <table>
            <caption>
              Original admitted history inputs (CSV numeric ingestion applied)
            </caption>
            <thead>
              <tr>
                <th>Column</th>
                <th>Value</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(value, name) in selected.values" :key="name">
                <th scope="row">{{ name }}</th>
                <td>{{ displayValue(value) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </template>
    </template>
  </section>
</template>
<style scoped lang="scss">
.chart-scroll {
  overflow-x: auto;
  max-width: 100%;
  &:focus-visible {
    outline: 2px solid currentColor;
    outline-offset: 2px;
  }
}
svg {
  display: block;
  min-width: 50rem;
  width: 100%;
  height: auto;
}
text {
  font-size: 14px;
  fill: currentColor;
}
label {
  display: grid;
  gap: 0.3rem;
  margin-block: 0.6rem;
}
input,
select {
  min-width: 0;
  max-width: 100%;
  width: 100%;
  box-sizing: border-box;
}
.table-scroll {
  overflow-x: auto;
  max-width: 100%;
}
th,
td {
  text-align: left;
  padding: 0.3rem;
}
code {
  overflow-wrap: anywhere;
}
</style>
