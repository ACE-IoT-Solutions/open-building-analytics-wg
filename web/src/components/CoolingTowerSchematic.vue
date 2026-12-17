<script setup lang="ts">
import { computed, useId } from "vue";
const props = defineProps<{
  bindings: { name: string; sourceRole: string; unit: string }[];
  highlighted?: string;
  textAlternative?: string;
}>();
const points = [
  {
    sourceRole: "supply_condenser_water_temperature",
    label: "Condenser-water supply",
    detail: "Declared station; port unspecified",
    x: 295,
    y: 205,
    kind: "water",
  },
  {
    sourceRole: "weather_service_air_wet_bulb_temperature",
    label: "Weather-service wet bulb",
    detail: "External exposure requires qualification",
    x: 825,
    y: 205,
    kind: "weather",
  },
  ...[
    [
      "cooling_tower_fan_command",
      "Fan command",
      "Numeric indicator; no full-speed claim",
    ],
    [
      "pump_operating_status",
      "Pump operation proof",
      "Priority proof; owner must be declared",
    ],
    [
      "chiller_operating_status",
      "Chiller operation proof",
      "Separate equipment association",
    ],
    [
      "chilled_water_volume_flow_rate",
      "Chilled-water volume flow",
      "Proof association; no circuit substitution",
    ],
    [
      "chilled_water_pump_command",
      "Chilled-water pump command",
      "Preserve this source key and ownership",
    ],
    [
      "operating_status",
      "Resolved operation proof",
      "Explicit independent provenance",
    ],
  ].map(([sourceRole, label, detail], index) => ({
    sourceRole,
    label,
    detail,
    x: 210 + (index % 3) * 340,
    y: 430 + Math.floor(index / 3) * 110,
    kind: "evidence",
  })),
];
const shown = computed(() =>
  props.bindings.flatMap((binding) => {
    const point = points.find(
      (point) => point.sourceRole === binding.sourceRole,
    );
    return point ? [{ ...point, ...binding }] : [];
  }),
);
const unplaced = computed(() =>
  props.bindings.filter(
    (binding) =>
      !points.some((point) => point.sourceRole === binding.sourceRole),
  ),
);
const uid = `cooling-tower-${useId()}`;
const description = computed(() =>
  [
    "A declared condenser-water supply station and a separate external weather-service wet-bulb input are two different contexts. Weather is not a tower-mounted sensor or hydraulic port.",
    "The source names do not establish tower or chiller ports, pipe direction, a closed loop, pump order, feeders or served loads. No such connections are drawn.",
    "Fan command and ranked operation proof are numeric source screening evidence, not Boolean ontology truth, fan power or proof of full speed. The chilled-water flow and command keys remain chilled-water evidence with explicitly qualified association; they are not renamed condenser-water points.",
    "APR and FAN require fan command; OPT uses only the two temperature operands and has no fan-command gate. Optional proof ownership and resolved-proof provenance require independent qualification.",
    `Displayed bindings: ${shown.value.map((p) => `${p.label} (${p.name}; ${p.sourceRole})`).join("; ")}.`,
    unplaced.value.length
      ? `Bindings with no schematic anchor: ${unplaced.value.map((p) => p.name).join(", ")}.`
      : "",
    props.textAlternative || "",
  ]
    .filter(Boolean)
    .join(" "),
);
</script>
<template>
  <figure class="cooling-tower-schematic">
    <p :id="`${uid}-hint`">
      Focus the diagram and use arrow keys to scroll on a small screen.
    </p>
    <div
      class="tower-scroll"
      role="region"
      aria-label="Cooling-tower diagram viewer"
      :aria-describedby="`${uid}-hint`"
      tabindex="0"
    >
      <svg
        viewBox="0 0 1100 680"
        role="img"
        :aria-labelledby="`${uid}-title`"
        :aria-describedby="`${uid}-description`"
      >
        <title :id="`${uid}-title`">
          Condenser-water station, external weather and separate proof evidence
        </title>
        <desc :id="`${uid}-description`">{{ description }}</desc>
        <rect class="boundary" x="35" y="80" width="520" height="250" rx="6" />
        <text x="295" y="115">Declared condenser-water analysis boundary</text>
        <text class="detail" x="295" y="145">
          Temperature station requires explicit site evidence
        </text>
        <path class="water-line" d="M160 205 H430" />
        <rect class="external" x="600" y="80" width="465" height="250" rx="6" />
        <text x="825" y="115">External weather-service context</text>
        <text class="detail" x="825" y="145">
          No hydraulic connection or sensor-location inference
        </text>
        <rect
          class="evidence-panel"
          x="35"
          y="375"
          width="1030"
          height="280"
          rx="6"
        />
        <text x="550" y="405">
          Separate command and operation evidence · no physical stations
        </text>
        <g
          v-for="point in shown"
          :id="`${uid}-${point.name}`"
          :key="point.name"
          :data-point-role="point.name"
          :data-source-role="point.sourceRole"
          :class="[
            'binding',
            `tower-${point.kind}`,
            { 'point-highlighted': highlighted === point.name },
          ]"
          :transform="`translate(${point.x}, ${point.y})`"
        >
          <title>{{ point.name }}: {{ point.label }}</title>
          <rect
            v-if="point.kind === 'evidence'"
            x="-157"
            y="-10"
            width="314"
            height="90"
            rx="4"
          />
          <circle v-else r="11" />
          <text :y="point.kind === 'evidence' ? 20 : 40">
            {{ point.label }}
          </text>
          <text :y="point.kind === 'evidence' ? 47 : 65" class="detail">
            {{ point.detail }}
          </text>
        </g>
      </svg>
    </div>
    <figcaption>
      This source-intake diagram is not a registered card or installed plant. It
      locates no tower/chiller port and invents no water circuit. Weather is
      external context. Fan command is a numeric screening indicator, not a fan
      energy measurement or full-speed assertion. Display units belong to the
      declared preview; no values or units are converted here.
    </figcaption>
    <details>
      <summary>Cooling-tower diagram as text</summary>
      <p>{{ description }}</p>
    </details>
    <p v-if="unplaced.length" class="unplaced">
      No schematic anchor: {{ unplaced.map((point) => point.name).join(", ") }}
    </p>
  </figure>
</template>
<style scoped lang="scss">
.tower-scroll {
  overflow-x: auto;
  border: 1px solid var(--oba-border);
  border-radius: 0.3rem;
  padding: 0.4rem;
}
.tower-scroll:focus-visible {
  outline: 3px solid var(--oba-brand-cyan);
  outline-offset: 3px;
}
svg {
  display: block;
  width: 100%;
  min-width: 950px;
  color: var(--oba-text);
}
text {
  fill: currentColor;
  font-size: 18px;
  text-anchor: middle;
}
path,
rect,
circle {
  stroke: currentColor;
  stroke-width: 2;
  fill: var(--oba-bg-panel);
}
.water-line {
  fill: none;
}
.external,
.evidence-panel {
  stroke-dasharray: 5 5;
}
.detail {
  font-size: 14px;
}
.binding.point-highlighted {
  color: var(--oba-brand-cyan);
  rect,
  circle {
    stroke-width: 4;
  }
  text {
    font-weight: 700;
  }
}
figcaption {
  margin-top: 0.75rem;
}
.unplaced {
  overflow-wrap: anywhere;
}
</style>
