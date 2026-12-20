<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref, useId } from "vue";
import type { RuleOutput } from "../lib/runtime";
import type { TracePanel } from "../lib/samples/catalog";
import {
  displayNumber,
  displayUnit,
  extent,
  heldPath,
  nearestSample,
  reading,
} from "../lib/samples/geometry";
const props = defineProps<{
  rows: Record<string, string>[];
  panels: TracePanel[];
  result: RuleOutput;
  selected: number;
  maxGap: number;
  imperial: boolean;
}>();
const emit = defineEmits<{ inspect: [index: number] }>();
const uid = useId().replaceAll(":", "");
const times = computed(() =>
  props.rows.map((row) => Date.parse(row.timestamp_utc) / 1000),
);
const origin = computed(() => times.value[0]);
const span = computed(() => times.value.at(-1)! - origin.value || 1);
const canvas = ref<HTMLDivElement>();
const canvasWidth = ref(980);
const left = 84,
  rowHeight = 176;
const width = computed(() => canvasWidth.value - left - 24);
let observer: ResizeObserver | undefined;
onMounted(() => {
  observer = new ResizeObserver((entries) => {
    canvasWidth.value = Math.max(
      320,
      Math.min(980, entries[0].contentRect.width),
    );
  });
  if (canvas.value) observer.observe(canvas.value);
});
onUnmounted(() => observer?.disconnect());
const x = (time: number) =>
  left + (width.value * (time - origin.value)) / span.value;
const stateTop = computed(() => props.panels.length * rowHeight + 12);
const height = computed(() => stateTop.value + 125);
const plots = computed(() =>
  props.panels.map((panel, index) => {
    const series = panel.series.map((s) => ({
      ...s,
      values: props.rows.map((row) =>
        displayNumber(reading(row[s.role]), panel.unit, props.imperial),
      ),
    }));
    const domain = panel.domain?.map((v) =>
      displayNumber(v, panel.unit, props.imperial),
    ) as [number, number] | undefined;
    const bounds = extent(
      series.flatMap((s) => s.values),
      domain,
    );
    const top = index * rowHeight + 36;
    const y = (value: number) =>
      top + 112 - (112 * (value - bounds[0])) / (bounds[1] - bounds[0]);
    return {
      ...panel,
      unit: displayUnit(panel.unit, props.imperial),
      top,
      y,
      bounds,
      ticks: panel.ticks?.map((v) =>
        displayNumber(v, panel.unit, props.imperial),
      ) ?? [bounds[1], (bounds[0] + bounds[1]) / 2, bounds[0]],
      series: series.map((s) => ({
        ...s,
        path: heldPath(times.value, s.values, props.maxGap, x, y),
      })),
    };
  }),
);
const intervals = computed(() => {
  const t = props.result.timeline;
  return Array.from(t.timestamps)
    .slice(0, -1)
    .map((time, i) => ({
      time,
      end: t.timestamps[i + 1],
      upper: t.raw[i],
      lower: t.confirmed[i],
    }));
});
const gaps = computed(() =>
  times.value
    .slice(0, -1)
    .flatMap((time, i) =>
      times.value[i + 1] - time > props.maxGap
        ? [{ time, end: times.value[i + 1] }]
        : [],
    ),
);
const firstFlag = computed(() => {
  const index = props.result.timeline.confirmed.findIndex(
    (value) => value === 1,
  );
  return index < 0 ? null : props.result.timeline.timestamps[index];
});
const elapsed = (time: number) =>
  Number(((time - origin.value) / 60).toFixed(1));
const category = (flag: number) =>
  flag === 1 ? "flagged" : flag === 0 ? "clear" : "unknown";
function inspectAt(event: PointerEvent) {
  const box = (event.currentTarget as SVGSVGElement).getBoundingClientRect();
  const point = ((event.clientX - box.left) * canvasWidth.value) / box.width;
  const time =
    origin.value +
    Math.max(0, Math.min(1, (point - left) / width.value)) * span.value;
  emit("inspect", nearestSample(times.value, time));
}
</script>
<template>
  <figure class="sample-trace">
    <div class="trace-legends">
      <div v-for="plot in plots" :key="plot.title" class="trace-legend">
        <strong
          >{{ plot.title }}
          <small>{{
            plot.unit === "1" ? "source units" : plot.unit
          }}</small></strong
        >
        <span v-for="(series, i) in plot.series" :key="series.role"
          ><i :class="`trace-key series-${i}`" aria-hidden="true" />{{
            series.label
          }}</span
        >
      </div>
    </div>
    <div
      ref="canvas"
      class="trace-scroll"
      tabindex="0"
      role="region"
      aria-label="Time-series chart"
    >
      <svg
        :viewBox="`0 0 ${canvasWidth} ${height}`"
        role="img"
        :aria-labelledby="`${uid}-title ${uid}-desc`"
        @pointermove="inspectAt"
        @pointerdown="inspectAt"
      >
        <title :id="`${uid}-title`">
          Observations and native fault states over elapsed minutes
        </title>
        <desc :id="`${uid}-desc`">
          Each panel has its own labeled unit scale. Lines hold observed values
          until the next sample and break at missing readings or large gaps.
          Orange shading follows confirmed worker intervals. Raw condition and
          confirmed lanes show native states. Use the sample slider and data
          table for exact values.
        </desc>
        <defs>
          <pattern
            :id="`${uid}-unknown`"
            width="7"
            height="7"
            patternUnits="userSpaceOnUse"
          >
            <rect width="7" height="7" class="unknown-fill" />
            <path d="M-1 1 L6 8 M4 -1 L8 3" class="unknown-hatch" />
          </pattern>
        </defs>
        <g v-for="plot in plots" :key="plot.title">
          <text :x="left" :y="plot.top - 21" class="plot-title">
            {{ plot.title }}
          </text>
          <text x="4" :y="plot.top - 21" class="plot-tick">
            {{ plot.unit }}
          </text>
          <rect
            :x="left"
            :y="plot.top"
            :width="width"
            height="112"
            class="plot-surface"
          />
          <g v-for="tick in plot.ticks" :key="tick">
            <line
              :x1="left"
              :x2="left + width"
              :y1="plot.y(tick)"
              :y2="plot.y(tick)"
              class="plot-grid"
            />
            <text
              :x="left - 12"
              :y="plot.y(tick) + 4"
              text-anchor="end"
              class="plot-tick"
            >
              {{ Number(tick.toFixed(plot.unit === "in. w.g." ? 3 : 1)) }}
            </text>
          </g>
          <template v-for="interval in intervals" :key="interval.time">
            <rect
              v-if="interval.lower === 1"
              :x="x(interval.time)"
              :y="plot.top"
              :width="Math.max(0, x(interval.end) - x(interval.time))"
              height="112"
              class="confirmed-wash"
            />
          </template>
          <g v-for="gap in gaps" :key="gap.time">
            <rect
              :x="x(gap.time)"
              :y="plot.top"
              :width="x(gap.end) - x(gap.time)"
              height="112"
              :fill="`url(#${uid}-unknown)`"
              opacity="0.5"
            />
            <text
              v-if="x(gap.end) - x(gap.time) > 150"
              :x="(x(gap.time) + x(gap.end)) / 2"
              :y="plot.top + 62"
              text-anchor="middle"
              class="plot-tick"
            >
              No observations · {{ elapsed(gap.end) - elapsed(gap.time) }} min
            </text>
          </g>
          <g v-for="(series, i) in plot.series" :key="series.role">
            <path :d="series.path" :class="`trace-line series-${i}`" />
            <circle
              v-for="(value, j) in series.values"
              :key="j"
              :cx="x(times[j])"
              :cy="Number.isFinite(value) ? plot.y(value) : plot.top"
              :r="Number.isFinite(value) ? 2.8 : 0"
              :class="`trace-dot series-${i}`"
            />
            <circle
              v-if="Number.isFinite(series.values[selected])"
              :cx="x(times[selected])"
              :cy="plot.y(series.values[selected])"
              r="5.5"
              :class="`trace-selected series-${i}`"
            />
          </g>
        </g>
        <line
          v-if="firstFlag !== null"
          :x1="x(firstFlag)"
          :x2="x(firstFlag)"
          y1="30"
          :y2="stateTop + 63"
          class="confirmation-marker"
        />
        <text
          v-if="firstFlag !== null"
          :x="x(firstFlag) + (x(firstFlag) > canvasWidth - 160 ? -8 : 8)"
          y="30"
          :text-anchor="x(firstFlag) > canvasWidth - 160 ? 'end' : 'start'"
          class="confirmation-label"
        >
          Confirmed at {{ elapsed(firstFlag) }} min
        </text>
        <g v-for="(lane, i) in ['Raw condition', 'Confirmed']" :key="lane">
          <text x="4" :y="stateTop + i * 32 + 16" class="plot-tick">
            {{ lane }}
          </text>
          <rect
            v-for="interval in intervals"
            :key="interval.time"
            :x="x(interval.time)"
            :y="stateTop + i * 32"
            :width="Math.max(0, x(interval.end) - x(interval.time))"
            height="23"
            :class="`state-interval state-${category(i ? interval.lower : interval.upper)}`"
            :fill="
              (i ? interval.lower : interval.upper) < 0
                ? `url(#${uid}-unknown)`
                : undefined
            "
          />
        </g>
        <line
          :x1="x(times[selected])"
          :x2="x(times[selected])"
          y1="32"
          :y2="stateTop + 63"
          class="sample-cursor"
        />
        <g v-for="fraction in [0, 0.25, 0.5, 0.75, 1]" :key="fraction">
          <text
            :x="left + width * fraction"
            :y="stateTop + 85"
            :text-anchor="
              fraction === 0 ? 'start' : fraction === 1 ? 'end' : 'middle'
            "
            class="plot-tick"
          >
            {{ Number(((span * fraction) / 60).toFixed(1)) }}
          </text>
        </g>
        <text
          :x="left + width / 2"
          :y="stateTop + 113"
          text-anchor="middle"
          class="axis-title"
        >
          Elapsed time · minutes
        </text>
      </svg>
    </div>
    <figcaption class="trace-caption">
      <span><i class="state-key flagged" aria-hidden="true" />Flagged</span>
      <span><i class="state-key clear" aria-hidden="true" />Clear flag</span>
      <span
        ><i class="state-key unknown" aria-hidden="true" />Not assessed /
        gap</span
      >
      <span
        >Hover or use the sample slider to inspect. No hold is drawn beyond the
        last observation.</span
      >
    </figcaption>
  </figure>
</template>
