<script setup lang="ts">
import { computed, ref } from "vue";
import type { CusumHandFigure } from "../lib/lessons";
const props = defineProps<{ figure: CusumHandFigure }>();
const selected = ref(props.figure.presets[0].id);
const preset = computed(() =>
  props.figure.presets.find((item) => item.id === selected.value)!,
);
// Geometry of immutable, independently authored values only. No recurrence or alarm comparison.
const x = (index: number) => 90 + index * 160;
const y = (value: number) => 220 - value * 22;
const path = (values: number[]) =>
  values.map((value, index) => `${x(index)},${y(value)}`).join(" ");
</script>
<template>
  <div class="cusum-hand-chart">
    <p>
      Pre-authored hand example, not native evaluation. Select a frozen preset;
      changing an arbitrary calibration awaits an admitted native VPACC
      evaluator.
    </p>
    <div role="group" aria-label="CUSUM hand example preset">
      <button
        v-for="item in figure.presets"
        :key="item.id"
        type="button"
        :aria-pressed="item.id === selected"
        @click="selected = item.id"
      >
        {{ item.label }}
      </button>
    </div>
    <div
      class="table-scroll"
      tabindex="0"
      role="region"
      aria-label="CUSUM hand chart"
    >
      <svg viewBox="0 0 720 280" role="img" :aria-label="figure.alt">
        <line x1="70" y1="220" x2="630" y2="220" />
        <line
          class="limit"
          x1="70"
          :y1="y(preset.hPlus)"
          x2="630"
          :y2="y(preset.hPlus)"
        />
        <text x="72" :y="y(preset.hPlus) - 8">
          Upper strict limit {{ preset.hPlus }}
        </text>
        <polyline class="upper" :points="path(figure.S)" />
        <polyline class="lower" :points="path(figure.T)" />
        <g v-for="(value, index) in figure.S" :key="index">
          <circle class="upper" :cx="x(index)" :cy="y(value)" r="5" />
          <text :x="x(index)" y="246" text-anchor="middle">
            {{ index + 1 }}
          </text>
        </g>
        <text x="350" y="273" text-anchor="middle">
          Already-eligible observation; zero initial sums
        </text>
      </svg>
    </div>
    <p>
      Upper S is solid; signed lower T is dashed at zero. Color is supplemental.
    </p>
    <div class="table-scroll">
      <table>
        <caption>
          Exact frozen hand values;
          {{
            preset.label
          }}
        </caption>
        <thead>
          <tr>
            <th>Observation</th>
            <th>Error (K)</th>
            <th>z (1)</th>
            <th>S (1)</th>
            <th>T (1)</th>
            <th>Stored raw and confirmed</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(value, index) in figure.S" :key="index">
            <th>{{ index + 1 }}</th>
            <td>{{ figure.error[index] }}</td>
            <td>{{ figure.z[index] }}</td>
            <td>{{ value }}</td>
            <td>{{ figure.T[index] }}</td>
            <td>{{ preset.raw[index] ? "Fault" : "No CUSUM alarm" }}</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
<style scoped lang="scss">
.cusum-hand-chart {
  svg {
    min-width: 720px;
    width: 100%;
    height: auto;
  }
  line,
  polyline {
    stroke: var(--oba-text);
    stroke-width: 2;
    fill: none;
  }
  .limit {
    stroke-dasharray: 3 4;
  }
  .lower {
    stroke-dasharray: 10 5;
  }
  circle {
    fill: var(--oba-text);
  }
  text {
    fill: var(--oba-text);
    font-size: 13px;
  }
  button {
    margin: 0.25rem 0.5rem 0.5rem 0;
  }
}
</style>
