<script setup lang="ts">
import { computed } from "vue";
const props = defineProps<{
  title: string;
  unit: string;
  times: number[];
  series: { label: string; values: number[] }[];
  sample: number;
}>();
const extent = computed(() => {
  const values = props.series.flatMap((item) => item.values);
  return [Math.min(...values), Math.max(...values)];
});
const x = (index: number) =>
  70 + (690 * props.times[index]) / (props.times.at(-1) || 1);
const y = (value: number) =>
  195 -
  (150 * (value - extent.value[0])) / (extent.value[1] - extent.value[0] || 1);
const path = (values: number[]) =>
  values
    .map((value, index) => `${index ? "L" : "M"}${x(index)},${y(value)}`)
    .join(" ");
</script>
<template>
  <figure>
    <figcaption>{{ title }}</figcaption>
    <div
      class="observation-scroll"
      tabindex="0"
      role="region"
      :aria-label="`${title} chart viewer`"
    >
      <svg
        viewBox="0 0 800 255"
        role="img"
        :aria-label="`${title}, ${unit}, against elapsed source-clock minutes. ${series.map((item) => item.label).join('; ')}. Selected values follow in the table.`"
      >
        <line x1="70" y1="195" x2="760" y2="195" />
        <text x="6" y="48">{{ extent[1].toFixed(1) }}</text>
        <text x="6" y="195">{{ extent[0].toFixed(1) }}</text>
        <text x="6" y="24">{{ unit }}</text>
        <g v-for="minute in [0, 60, 120, 180, 239]" :key="minute">
          <text
            :x="70 + (690 * minute * 60) / (times.at(-1) || 1)"
            y="218"
            text-anchor="middle"
          >
            {{ minute }}
          </text>
        </g>
        <text x="410" y="245" text-anchor="middle">
          Elapsed source-clock minutes
        </text>
        <path
          v-for="(item, index) in series"
          :key="item.label"
          :d="path(item.values)"
          fill="none"
          :class="`series-${index}`"
        />
        <line :x1="x(sample)" :x2="x(sample)" y1="35" y2="195" class="cursor" />
      </svg>
    </div>
    <ul class="observation-legend">
      <li v-for="(item, index) in series" :key="item.label">
        <span :class="`swatch series-${index}`" aria-hidden="true" />{{
          item.label
        }}
      </li>
    </ul>
    <p>
      On narrow screens, focus the chart and use the left/right arrow keys to
      pan. The table gives the selected source values.
    </p>
  </figure>
</template>
<style scoped lang="scss">
figure {
  margin: 1.5rem 0;
}
figcaption {
  font-weight: 700;
}
.observation-scroll {
  overflow-x: auto;
}
svg {
  display: block;
  width: 100%;
  min-width: 640px;
}
text {
  fill: var(--oba-text);
  font-size: 13px;
}
line {
  stroke: var(--oba-border);
}
path {
  stroke-width: 2;
}
.series-0 {
  stroke: var(--oba-brand-cyan);
  border-color: var(--oba-brand-cyan);
}
.series-1 {
  stroke: var(--oba-brand-orange);
  border-color: var(--oba-brand-orange);
  stroke-dasharray: 7 3;
}
.series-2 {
  stroke: var(--oba-text);
  border-color: var(--oba-text);
  stroke-dasharray: 2 4;
}
.series-3 {
  stroke: var(--oba-brand-cyan);
  border-color: var(--oba-brand-cyan);
  stroke-dasharray: 10 3 2 3;
}
.cursor {
  stroke: var(--oba-text);
  stroke-dasharray: 3 3;
}
.observation-legend {
  padding: 0;
  list-style: none;
  display: flex;
  flex-wrap: wrap;
  gap: 1rem;
}
.swatch {
  display: inline-block;
  width: 1.5rem;
  border-top-width: 3px;
  border-top-style: solid;
  margin-right: 0.5rem;
  vertical-align: middle;
}
.swatch.series-1 {
  border-top-style: dashed;
}
.swatch.series-3 {
  border-top-style: dashed;
}
.swatch.series-2 {
  border-top-style: dotted;
}
</style>
