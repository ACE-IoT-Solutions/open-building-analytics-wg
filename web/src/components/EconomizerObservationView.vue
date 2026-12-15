<script setup lang="ts">
import { computed, onUnmounted, ref, shallowRef, watch } from "vue";
import type { Rule } from "../lib/content";
import type { EconomizerEngine } from "../lib/economizer/runtime";
import type { Observation, Snapshot } from "../lib/economizer/protocol";
import { displayValue, inputGeometry } from "../lib/economizer/geometry";
const props = defineProps<{
  rule: Rule;
  engine: EconomizerEngine;
  snapshot: Snapshot;
  index: number;
}>();
const emit = defineEmits<{ "update:index": [value: number] }>();
const points = shallowRef<Observation[]>([]),
  error = ref("");
const column = ref(
  props.snapshot.inputColumns.find((name) =>
    [...props.rule.roles.required, ...props.rule.roles.optional].some(
      (role) => role.name === name && role.unit === "°C",
    ),
  ) ||
    props.snapshot.inputColumns[0] ||
    "",
);
const selected = computed(() =>
  points.value.find((point) => point.index === props.index),
);
const geometry = computed(() => inputGeometry(points.value, column.value));
const unit = computed(
  () =>
    [...props.rule.roles.required, ...props.rule.roles.optional].find(
      (role) => role.name === column.value,
    )?.unit || "unit not declared",
);
let sequence = 0;
watch(
  () => [props.snapshot.token, props.index],
  async () => {
    const current = ++sequence;
    points.value = [];
    error.value = "";
    if (!props.snapshot.count) return;
    if (
      !Number.isSafeInteger(props.index) ||
      props.index < 0 ||
      props.index >= props.snapshot.count
    ) {
      error.value = "Choose an existing original observation index.";
      return;
    }
    const start = Math.max(
      0,
      Math.min(props.index - 99, props.snapshot.count - 200),
    );
    try {
      const rows = await props.engine.window(props.snapshot.token, start, 200);
      if (current === sequence) points.value = rows;
    } catch (failure) {
      if (current === sequence) error.value = String(failure);
    }
  },
  { immediate: true },
);
onUnmounted(() => {
  sequence++;
});
function scrub(event: Event) {
  emit("update:index", Number((event.target as HTMLInputElement).value));
}
</script>
<template>
  <section
    aria-label="Observation-index native result view"
    :data-view-index="selected?.index"
    :data-token="snapshot.token"
  >
    <h5>Observation-index input trend and native marks</h5>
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
    <template v-if="snapshot.count">
      <label
        >Caller history column<select v-model="column">
          <option
            v-for="name in snapshot.inputColumns"
            :key="name"
            :value="name"
          >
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
          :max="snapshot.count - 1"
          step="1"
          :value="index"
          @input="scrub"
      /></label>
      <label
        >Original observation index (zero based)<input
          type="number"
          min="0"
          :max="snapshot.count - 1"
          step="1"
          :value="index"
          @input="scrub"
      /></label>
      <p v-if="error" role="alert">{{ error }}</p>
      <p v-else-if="!selected" role="status">
        Reading original input rows and native marks…
      </p>
      <svg
        v-if="points.length"
        viewBox="0 0 800 250"
        role="img"
        aria-label="Observation-index input trend with native raw and confirmed per-row marks"
        :data-count="points.length"
      >
        <title>Evenly spaced observation-index view</title>
        <desc>
          Caller history values with gaps for missing data, followed by
          individual native raw and confirmed Boolean marks. This is not a
          duration plot or a health certificate.
        </desc>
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
        <text x="3" y="185">raw</text>
        <text x="3" y="215">confirmed</text>
        <template v-for="(point, offset) in points" :key="point.index">
          <circle
            :cx="geometry.x(offset)"
            cy="180"
            r="3"
            :fill="point.raw ? '#ad4515' : '#9aa7aa'"
            :data-raw-index="point.index"
            :data-value="String(point.raw)"
          />
          <circle
            :cx="geometry.x(offset)"
            cy="210"
            r="3"
            :fill="point.confirmed ? '#ad4515' : '#9aa7aa'"
            :data-confirmed-index="point.index"
            :data-value="String(point.confirmed)"
          />
        </template>
        <text x="45" y="245">{{ points[0]?.index }}</text>
        <text x="755" y="245" text-anchor="end">
          {{ points.at(-1)?.index }} (index)
        </text>
      </svg>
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
        <table>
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
              <td>{{ selected.raw }}</td>
              <td>{{ selected.confirmed }}</td>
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
svg {
  display: block;
  width: 100%;
  height: auto;
}
text {
  font-size: 11px;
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
