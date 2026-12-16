<script setup lang="ts">
import { computed, ref, shallowRef, watch, onUnmounted } from "vue";
import type { VpaccEngine } from "../lib/vpacc/runtime";
import type { Row, Snapshot } from "../lib/vpacc/protocol";
import { geometry, display } from "../lib/vpacc/geometry";
const props = defineProps<{
  engine: VpaccEngine;
  snapshot?: Snapshot;
  index: number;
  inputVersion: number;
}>();
const emit = defineEmits<{ "update:index": [value: number] }>();
const rows = shallowRef<Row[]>([]),
  indices = shallowRef<number[]>([]),
  count = ref(0),
  start = ref(0),
  error = ref(""),
  token = ref("");
let revision = 0,
  version = -1;
const selected = computed(() => rows.value[props.index - start.value]);
const ready = computed(
  () =>
    !!props.snapshot &&
    token.value === props.snapshot.token &&
    !!selected.value,
);
const plot = computed(() =>
  geometry(rows.value, props.snapshot?.limits || null),
);
const x = (offset: number) =>
  45 + (offset / Math.max(1, indices.value.length - 1)) * 710;
watch(
  () => [props.snapshot?.token, props.index, props.inputVersion],
  async () => {
    const current = ++revision;
    rows.value = [];
    token.value = "";
    error.value = "";
    if (version !== props.inputVersion) {
      version = props.inputVersion;
      indices.value = [];
      count.value = 0;
    }
    const snapshot = props.snapshot;
    if (!snapshot) return;
    count.value = snapshot.count;
    if (!snapshot.count) return;
    if (
      !Number.isSafeInteger(props.index) ||
      props.index < 0 ||
      props.index >= snapshot.count
    ) {
      error.value = "Choose an original row index.";
      return;
    }
    const offset = Math.max(
      0,
      Math.min(props.index - 99, snapshot.count - 200),
    );
    try {
      const view =
        snapshot.view?.start === offset
          ? snapshot.view
          : await props.engine.window(snapshot.token, offset, 200);
      if (current !== revision) return;
      if (
        start.value !== view.start ||
        indices.value.length !== view.rows.length
      ) {
        start.value = view.start;
        indices.value = view.rows.map((row) => row.index);
      }
      rows.value = view.rows;
      token.value = snapshot.token;
    } catch (value) {
      if (current === revision) error.value = String(value);
    }
  },
  { immediate: true },
);
onUnmounted(() => {
  revision++;
  rows.value = [];
  indices.value = [];
});
function scrub(event: Event) {
  emit("update:index", Number((event.target as HTMLInputElement).value));
}
</script>
<template>
  <section v-if="snapshot" aria-label="Rich native VPACC assessment">
    <h4>Native batch assessment</h4>
    <p>
      <code>{{ snapshot.policyId }}</code> · {{ snapshot.count }} original
      observations
    </p>
    <dl>
      <template v-for="(value, name) in snapshot.summary" :key="name"
        ><dt>{{ name }}</dt>
        <dd>{{ value === null ? "none" : value }}</dd></template
      >
    </dl>
    <p>
      Duration totals come only from exact native 60-second forward holds. Gaps
      and the endpoint add no held time. Peaks/crossings include instantaneous
      endpoint observations and are not physical fault counts.
    </p>
    <dl>
      <template v-for="(value, name) in snapshot.statistics" :key="name"
        ><dt>{{ name }}</dt>
        <dd>{{ value }}</dd></template
      >
    </dl>
    <p v-if="snapshot.limits">
      Declared commissioned limits: upper {{ snapshot.limits.upper }}, signed
      lower {{ snapshot.limits.lower }}. S/T are native signed normalized-error
      accumulators.
    </p>
    <p v-else>
      No plotted commissioned limits: the native channel/history has no rows.
      Structural omission is not a healthy assessment.
    </p>
  </section>
  <section
    v-show="snapshot || indices.length"
    aria-label="Native signed VPACC observation view"
    :data-token="ready ? token : undefined"
    :data-view-index="ready ? index : undefined"
  >
    <h4>Signed native S/T versus commissioned limits</h4>
    <p>
      Observation-index view: at most 200 consecutive original rows, evenly
      spaced. Every evaluation still uses the entire history. No absolute-time
      approximation, resampling, hidden endpoint sampler, held bands or
      synthetic timeline is used. Native reset/reason flags break the lines.
    </p>
    <template v-if="count">
      <label
        >VPACC observation scrubber<input
          type="range"
          min="0"
          :max="count - 1"
          step="1"
          :value="index"
          @input="scrub"
      /></label>
      <label
        >VPACC original row index<input
          type="number"
          min="0"
          :max="count - 1"
          step="1"
          :value="index"
          @input="scrub"
      /></label>
      <p v-if="error" role="alert">{{ error }}</p>
      <p v-else-if="!ready" role="status">
        Native marks are invalidated while the complete current batch is
        evaluated.
      </p>
      <svg
        viewBox="0 0 800 240"
        role="img"
        aria-label="Native signed upper and lower CUSUM with commissioned limits"
        :data-count="ready ? rows.length : undefined"
      >
        <title>
          Native S and signed T; original consecutive observation indices
        </title>
        <desc>
          Orange upper and blue lower sums, dashed commissioned limits, reset
          ticks. Missing evidence remains native null, distinct from reset zero.
        </desc>
        <g :visibility="ready ? undefined : 'hidden'">
          <path
            :d="ready ? plot.upper : ''"
            fill="none"
            stroke="#ad4515"
            stroke-width="1.5"
            data-series="upper"
          />
          <path
            :d="ready ? plot.lower : ''"
            fill="none"
            stroke="#196a9a"
            stroke-width="1.5"
            data-series="lower"
          />
          <template v-if="snapshot?.limits">
            <line
              x1="45"
              x2="755"
              :y1="plot.y(snapshot.limits.upper)"
              :y2="plot.y(snapshot.limits.upper)"
              stroke="#ad4515"
              stroke-dasharray="5 4"
              data-limit="upper"
            />
            <line
              x1="45"
              x2="755"
              :y1="plot.y(snapshot.limits.lower)"
              :y2="plot.y(snapshot.limits.lower)"
              stroke="#196a9a"
              stroke-dasharray="5 4"
              data-limit="lower"
            />
          </template>
          <template v-for="(original, offset) in indices" :key="original">
            <circle
              :cx="x(offset)"
              :cy="ready ? plot.y(rows[offset].upperCusum) : 0"
              :r="rows[offset]?.upperCrossing ? 3 : 1.5"
              fill="#ad4515"
              :data-upper-index="ready ? original : undefined"
              :data-value="ready ? String(rows[offset].upperCusum) : undefined"
            />
            <circle
              :cx="x(offset)"
              :cy="ready ? plot.y(rows[offset].lowerCusum) : 0"
              :r="rows[offset]?.lowerCrossing ? 3 : 1.5"
              fill="#196a9a"
              :data-lower-index="ready ? original : undefined"
              :data-value="ready ? String(rows[offset].lowerCusum) : undefined"
            />
            <line
              v-if="rows[offset]?.resetReasons.length"
              :x1="x(offset)"
              :x2="x(offset)"
              y1="190"
              y2="200"
              stroke="currentColor"
              :data-reset-index="original"
            />
          </template>
        </g>
        <text x="45" y="225">{{ indices[0] }}</text>
        <text x="755" y="225" text-anchor="end">
          {{ indices.at(-1) }} (index)
        </text>
      </svg>
      <p>
        Native null means unknown/not computed, never numerical zero. Warmup and
        reset S/T zeros are actual native values. Larger dots are native
        directional crossings. No ordinary alarm reset is inferred.
      </p>
      <template v-if="ready && selected">
        <p>
          Original clock:
          <code data-vpacc-clock>{{ display(selected.timestamp) }}</code>
        </p>
        <div
          class="table-scroll"
          role="region"
          aria-label="Current rich VPACC native row"
          tabindex="0"
        >
          <table>
            <caption>
              Current original observation; native diagnostics unchanged
            </caption>
            <thead>
              <tr>
                <th>Field</th>
                <th>Native value</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(value, name) in selected" :key="name">
                <th scope="row">{{ name }}</th>
                <td>
                  {{
                    name === "rowReason" && value === null
                      ? "none"
                      : display(value)
                  }}
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </template>
    </template>
  </section>
</template>
<style scoped lang="scss">
section {
  max-width: 100%;
  overflow-wrap: anywhere;
}
svg {
  width: 100%;
  height: auto;
  display: block;
}
text {
  font-size: 12px;
  fill: currentColor;
}
label {
  display: grid;
  gap: 0.3rem;
  margin-block: 0.6rem;
}
input {
  width: 100%;
  max-width: 100%;
  box-sizing: border-box;
}
dl {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  gap: 0.3rem;
}
dd {
  margin: 0;
  font-family: monospace;
}
.table-scroll {
  max-width: 100%;
  overflow: auto;
}
th,
td {
  text-align: left;
  padding: 0.4rem;
}
</style>
