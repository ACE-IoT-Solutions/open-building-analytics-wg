<script setup lang="ts">
import { computed } from "vue";
import type { LessonFigureData } from "../lib/lessons";
const props = defineProps<{ figure: LessonFigureData }>();
const nodes = computed(() => props.figure.nodes || []);
const width = computed(() =>
  props.figure.kind === "flow"
    ? Math.max(720, ...nodes.value.map((node) => (node.column + 1) * 210 + 20))
    : 720,
);
const height = computed(() =>
  props.figure.kind === "flow"
    ? Math.max(150, ...nodes.value.map((node) => (node.lane + 1) * 130 + 20))
    : 280,
);
const node = (id: string) => nodes.value.find((item) => item.id === id)!;
const lines = (label: string) => {
  const words = label.split(" ");
  const result: string[] = [];
  for (const word of words) {
    if (!result.length || result.at(-1)!.length + word.length > 20)
      result.push(word);
    else result[result.length - 1] += ` ${word}`;
  }
  return result;
};
const y = (value: number) => {
  const chart = props.figure.chart!;
  return 220 - ((value - chart.min) / (chart.max - chart.min)) * 180;
};
const x = (index: number) =>
  80 + (index / (props.figure.chart!.points.length - 1)) * 560;
</script>
<template>
  <p class="pan-hint">
    Scroll horizontally to inspect the figure on a small screen. Focus the
    figure and use the arrow keys.
  </p>
  <div
    class="lesson-figure-scroll"
    role="region"
    :aria-label="figure.caption"
    tabindex="0"
  >
    <svg
      :viewBox="`0 0 ${width} ${height}`"
      :style="{ minWidth: `${width}px` }"
      role="img"
      :aria-label="figure.alt"
    >
      <template v-if="figure.kind === 'flow'">
        <g v-for="edge in figure.edges" :key="edge.fromId + edge.toId">
          <line
            :x1="node(edge.fromId).column * 210 + 195"
            :y1="node(edge.fromId).lane * 130 + 70"
            :x2="node(edge.toId).column * 210 + 15"
            :y2="node(edge.toId).lane * 130 + 70"
          />
          <text
            :x="node(edge.toId).column * 210 + 2"
            :y="node(edge.toId).lane * 130 + 75"
          >
            ›
          </text>
        </g>
        <g v-for="item in nodes" :key="item.id">
          <rect
            :x="item.column * 210 + 20"
            :y="item.lane * 130 + 25"
            width="175"
            height="90"
            rx="6"
          />
          <text
            :x="item.column * 210 + 107"
            :y="item.lane * 130 + 70 - (lines(item.label).length - 1) * 9"
            text-anchor="middle"
          >
            <tspan
              v-for="(line, index) in lines(item.label)"
              :key="index"
              :x="item.column * 210 + 107"
              :dy="index ? 18 : 0"
            >
              {{ line }}
            </tspan>
          </text>
        </g>
      </template>
      <template v-else-if="figure.chart">
        <rect
          class="band"
          x="80"
          :y="y(figure.chart.upper)"
          width="560"
          :height="y(figure.chart.lower) - y(figure.chart.upper)"
        />
        <line
          v-for="value in [
            figure.chart.lower,
            figure.chart.center,
            figure.chart.upper,
          ]"
          :key="value"
          x1="80"
          x2="640"
          :y1="y(value)"
          :y2="y(value)"
        />
        <text
          v-for="value in [
            figure.chart.lower,
            figure.chart.center,
            figure.chart.upper,
          ]"
          :key="`label-${value}`"
          x="70"
          :y="y(value) + 4"
          text-anchor="end"
        >
          {{ value }}
        </text>
        <text x="80" y="20">
          Illustrative error ({{ figure.chart.unit }}); fixed band, not fitted
          VPACC limits
        </text>
        <g v-for="(point, index) in figure.chart.points" :key="index">
          <circle :cx="x(index)" :cy="y(point.value)" r="5" />
          <text :x="x(index)" y="245" text-anchor="middle">
            {{ point.label }}
          </text>
        </g>
        <text x="360" y="270" text-anchor="middle">Observation</text>
      </template>
    </svg>
  </div>
  <details>
    <summary>Figure data as text</summary>
    <ol v-if="figure.nodes">
      <li v-for="item in figure.nodes" :key="item.id">{{ item.label }}</li>
    </ol>
    <table v-if="figure.chart">
      <caption>
        Illustrative error values ({{
          figure.chart.unit
        }})
      </caption>
      <thead>
        <tr>
          <th>Observation</th>
          <th>Error</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="(point, index) in figure.chart.points" :key="index">
          <td>{{ point.label }}</td>
          <td>{{ point.value }}</td>
        </tr>
      </tbody>
    </table>
  </details>
</template>
<style scoped lang="scss">
.lesson-figure-scroll {
  max-width: 100%;
  overflow: auto;
  border: 1px solid var(--oba-border);
  &:focus-visible {
    outline: 3px solid var(--oba-brand-cyan);
    outline-offset: 2px;
  }
}
svg {
  display: block;
  width: 100%;
  color: var(--oba-text);
}
text {
  fill: currentColor;
  font-size: 14px;
}
line {
  stroke: currentColor;
  stroke-width: 1.5;
}
rect {
  fill: var(--oba-bg-panel);
  stroke: currentColor;
}
.band {
  fill: var(--oba-brand-cyan);
  fill-opacity: 0.14;
  stroke: none;
}
circle {
  fill: currentColor;
}
.pan-hint {
  font-size: 0.9rem;
}
</style>
