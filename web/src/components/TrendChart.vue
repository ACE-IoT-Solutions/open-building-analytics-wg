<script setup lang="ts">
import { computed, ref } from "vue";
const props = defineProps<{
  rows: Record<string, string>[];
  roles: string[];
  timeline: { timestamps: Float64Array; raw: Int8Array; confirmed: Int8Array };
  sample: number;
  maxGap: number;
}>();
const role = ref(props.roles[0]);
const times = computed(() =>
  props.rows.map((row) => Date.parse(row.timestamp_utc) / 1000),
);
const duration = computed(() => times.value.at(-1)! - times.value[0] || 1);
const values = computed(() =>
  props.rows.map((row) =>
    row[role.value] === "" ? NaN : Number(row[role.value]),
  ),
);
const extent = computed(() => {
  const finite = values.value.filter(Number.isFinite);
  return finite.length ? [Math.min(...finite), Math.max(...finite)] : [0, 1];
});
const bandX = (timestamp: number) =>
  80 + (690 * (timestamp - times.value[0])) / duration.value;
const x = (index: number) =>
  80 + (690 * (times.value[index] - times.value[0])) / duration.value;
const y = (value: number) =>
  165 -
  ((value - extent.value[0]) / (extent.value[1] - extent.value[0] || 1)) * 130;
const path = computed(() =>
  values.value
    .map((value, index) => {
      if (!Number.isFinite(value)) return "";
      if (
        !index ||
        !Number.isFinite(values.value[index - 1]) ||
        times.value[index] - times.value[index - 1] > props.maxGap
      )
        return `M${x(index)},${y(value)}`;
      return `H${x(index)} V${y(value)}`;
    })
    .join(" "),
);
interface Band {
  start: number;
  end: number;
  fill: "#777" | "#4a9470" | "#f6511d";
  gap: boolean;
}
// Keep one display record per native interval, including explicit gaps.
// Group only SVG nodes by color: no intervals, times or verdicts are downsampled.
function bands(values: Int8Array): Band[] {
  const result: Band[] = [];
  const timestamps = props.timeline.timestamps;
  for (let index = 0; index + 1 < timestamps.length; index++) {
    const start = timestamps[index];
    const end = timestamps[index + 1];
    const gap = end - start > props.maxGap;
    const fill =
      gap || values[index] < 0 ? "#777" : values[index] ? "#f6511d" : "#4a9470";
    result.push({ start, end, fill, gap });
  }
  return result;
}
function paths(values: Int8Array, y: number) {
  const geometry: Record<Band["fill"], string[]> = {
    "#777": [],
    "#4a9470": [],
    "#f6511d": [],
  };
  for (const band of bands(values)) {
    const x = bandX(band.start);
    const width = bandX(band.end) - x;
    geometry[band.fill].push(`M${x},${y}h${width}v25h${-width}Z`);
  }
  return Object.entries(geometry).map(([fill, commands]) => ({
    fill,
    d: commands.join(""),
  }));
}
const rawPaths = computed(() => paths(props.timeline.raw, 200));
const confirmedPaths = computed(() => paths(props.timeline.confirmed, 240));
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
        :d="path"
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
          v-for="band in rawPaths"
          :key="band.fill"
          data-band="raw"
          :d="band.d"
          :fill="band.fill"
        />
      </g>
      <g>
        <path
          v-for="band in confirmedPaths"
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
