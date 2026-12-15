<script setup lang="ts">
import { computed, ref, toRaw } from "vue";
import { DisplayCoordinates } from "../lib/display-coordinates";
const props = defineProps<{
  rows: Record<string, string>[];
  roles: string[];
  timeline: { timestamps: Float64Array; raw: Int8Array; confirmed: Int8Array };
  sample: number;
  coordinates?: Float64Array;
  maxGap: number;
  cadenceSeconds?: number;
}>();
const role = ref(props.roles[0]);
const displayCoordinates = new DisplayCoordinates();
const times = computed(() =>
  props.coordinates
    ? displayCoordinates.read(toRaw(props.coordinates))
    : toRaw(props.rows).map((row) => Date.parse(row.timestamp_utc) / 1000),
);
const duration = computed(() => times.value.at(-1)! - times.value[0] || 1);
const values = computed(() => {
  const name = role.value;
  return toRaw(props.rows).map((row) =>
    row[name] === "" ? NaN : Number(row[name]),
  );
});
const extent = computed(() => {
  const finite = values.value.filter(Number.isFinite);
  return finite.length ? [Math.min(...finite), Math.max(...finite)] : [0, 1];
});
const x = (index: number) =>
  80 + (690 * (times.value[index] - times.value[0])) / duration.value;
// Cache the signal path independently of native verdict updates.
const signal = computed(() => {
  const timestamps = times.value,
    samples = values.value;
  const [min, max] = extent.value;
  const span = duration.value,
    origin = timestamps[0],
    gap = props.maxGap;
  const px = (index: number) =>
    80 + (690 * (timestamps[index] - origin)) / span;
  const range = max - min;
  // Only the display range can overflow here; preserve ordinary geometry exactly.
  const scale = Number.isFinite(range)
    ? 1
    : Math.max(Math.abs(min), Math.abs(max));
  const py = Number.isFinite(range)
    ? (value: number) => 165 - ((value - min) / (range || 1)) * 130
    : (value: number) =>
        165 -
        ((value / scale - min / scale) / (max / scale - min / scale)) * 130;
  return samples
    .map((value, index) => {
      if (!Number.isFinite(value)) return "";
      return !index ||
        !Number.isFinite(samples[index - 1]) ||
        timestamps[index] - timestamps[index - 1] > gap ||
        (props.cadenceSeconds !== undefined &&
          timestamps[index] - timestamps[index - 1] !== props.cadenceSeconds)
        ? `M${px(index)},${py(value)}`
        : `H${px(index)} V${py(value)}`;
    })
    .join(" ");
});
interface Band {
  start: number;
  end: number;
  gap: boolean;
  upper: string;
  lower: string;
}
let geometryCache:
  | {
      timestamps: Float64Array;
      origin: number;
      span: number;
      gap: number;
      cadence?: number;
      bands: Band[];
    }
  | undefined;
const geometry = computed(() => {
  const timestamps = toRaw(props.timeline).timestamps;
  const origin = times.value[0],
    span = duration.value,
    gap = props.maxGap;
  if (
    geometryCache &&
    geometryCache.origin === origin &&
    geometryCache.span === span &&
    geometryCache.gap === gap &&
    geometryCache.cadence === props.cadenceSeconds &&
    timestamps.length === geometryCache.timestamps.length &&
    timestamps.every((time, index) => time === geometryCache!.timestamps[index])
  )
    return geometryCache.bands;
  const bands: Band[] = [];
  for (let index = 0; index + 1 < timestamps.length; index++) {
    const start = timestamps[index],
      end = timestamps[index + 1];
    const x = 80 + (690 * (start - origin)) / span;
    const width = 80 + (690 * (end - origin)) / span - x;
    const tail = `h${width}v25h${-width}Z`;
    // One exact display record per native interval, including explicit gaps.
    bands.push({
      start,
      end,
      gap:
        end - start > gap ||
        (props.cadenceSeconds !== undefined &&
          end - start !== props.cadenceSeconds),
      upper: `M${x},200${tail}`,
      lower: `M${x},240${tail}`,
    });
  }
  geometryCache = {
    timestamps,
    origin,
    span,
    gap,
    cadence: props.cadenceSeconds,
    bands,
  };
  return bands;
});
const bandPaths = computed(() => {
  const { raw, confirmed } = toRaw(props.timeline);
  const intervals = geometry.value;
  const rawCommands: string[][] = [[], [], []],
    confirmedCommands: string[][] = [[], [], []];
  for (let index = 0; index < intervals.length; index++) {
    const band = intervals[index];
    rawCommands[band.gap || raw[index] < 0 ? 0 : raw[index] ? 2 : 1].push(
      band.upper,
    );
    confirmedCommands[
      band.gap || confirmed[index] < 0 ? 0 : confirmed[index] ? 2 : 1
    ].push(band.lower);
  }
  const fills = ["#777", "#4a9470", "#f6511d"];
  return {
    upper: fills.map((fill, index) => ({
      fill,
      d: rawCommands[index].join(""),
    })),
    lower: fills.map((fill, index) => ({
      fill,
      d: confirmedCommands[index].join(""),
    })),
  };
});
</script>
<template>
  <figure>
    <label
      >Trend signal
      <select v-model="role">
        <option v-for="name in roles" :key="name">{{ name }}</option>
      </select></label
    >
    <svg
      viewBox="0 0 800 300"
      role="img"
      :aria-label="`${role} held-forward trend and raw and confirmed fault bands; orange is fault, green is false, gray is unassessed or gap`"
    >
      <path d="M80 25 V180 H770" fill="none" stroke="currentColor" />
      <text x="0" y="40" fill="currentColor" font-size="12">
        {{ extent[1] }}
      </text>
      <text x="0" y="170" fill="currentColor" font-size="12">
        {{ extent[0] }}
      </text>
      <path
        :d="signal"
        fill="none"
        stroke="var(--oba-brand-orange)"
        stroke-width="2"
      />
      <path
        :d="`M${x(sample)} 25 V265`"
        stroke="currentColor"
        stroke-dasharray="3 3"
      />
      <text x="0" y="220" fill="currentColor" font-size="12">Raw</text>
      <text x="0" y="260" fill="currentColor" font-size="12">Confirmed</text>
      <g>
        <path
          v-for="band in bandPaths.upper"
          :key="band.fill"
          data-band="raw"
          :d="band.d"
          :fill="band.fill"
        />
      </g>
      <g>
        <path
          v-for="band in bandPaths.lower"
          :key="band.fill"
          data-band="confirmed"
          :d="band.d"
          :fill="band.fill"
        />
      </g>
      <text x="80" y="290" fill="currentColor" font-size="10">
        {{ rows[0]?.timestamp_utc }}
      </text>
      <text
        x="770"
        y="290"
        text-anchor="end"
        fill="currentColor"
        font-size="10"
      >
        {{ rows.at(-1)?.timestamp_utc }}
      </text>
    </svg>
    <figcaption>
      Held-forward observations in canonical SI. Orange bands: fault; green:
      false; gray: unassessed or data gap. Band width represents elapsed time.
    </figcaption>
  </figure>
</template>
