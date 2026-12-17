<script setup lang="ts">
import { computed, useId } from "vue";
const props = defineProps<{
  roles: string[];
  registered?: boolean;
  highlighted?: string;
  textAlternative?: string;
}>();
const stations = [
  {
    role: "supply_chilled_water_temperature",
    label: "Supply leaving boundary",
    y: 205,
    labelY: -70,
  },
  {
    role: "return_chilled_water_temperature",
    label: "Return entering boundary",
    y: 275,
    labelY: 65,
  },
];
const evidence = [
  {
    role: "chilled_water_screening_pump_command",
    label: "Pump command",
    detail: "Numeric command · not percent",
  },
  {
    role: "chilled_water_screening_pump_operating_status",
    label: "Pump status evidence",
    detail: "Numeric indicator · not Boolean",
  },
  {
    role: "chilled_water_screening_chiller_operating_status",
    label: "Chiller status evidence",
    detail: "Numeric indicator · not Boolean",
  },
  {
    role: "chiller_electric_current",
    label: "Chiller current",
    detail: "Numeric equipment evidence",
  },
  {
    role: "chiller_electric_power",
    label: "Chiller power",
    detail: "Numeric equipment evidence",
  },
  {
    role: "chilled_water_volume_flow_rate",
    label: "Water volume flow",
    detail: "Numeric evidence · station unspecified",
  },
  {
    role: "chilled_water_screening_resolved_operating_status",
    label: "Resolved operation evidence",
    detail: "Numeric indicator · not Boolean",
  },
].map((point, index) => ({
  ...point,
  x: 210 + (index % 3) * 340,
  y: 440 + Math.floor(index / 3) * 105,
}));
const shownStations = computed(() =>
  stations.filter((point) => props.roles.includes(point.role)),
);
const shownEvidence = computed(() =>
  evidence.filter((point) => props.roles.includes(point.role)),
);
const unplaced = computed(() =>
  props.roles.filter(
    (role) => ![...stations, ...evidence].some((point) => point.role === role),
  ),
);
const uid = `chilled-water-${useId()}`;
const description = computed(() =>
  [
    "Illustrative chilled-water analysis boundary: supply leaves the declared boundary, passes illustrative loads, and return enters the same boundary.",
    "Only the two temperature bindings have qualified same-boundary station meanings. Their exact site locations require explicit station evidence.",
    "The separate panel holds logical equipment-scope evidence, not sensor stations or thermodynamic ports. Pump order, chiller ports, condenser circuit, feeder and served loads are not inferred.",
    "All nine proposed roles are numeric. Status indicators are not the existing Boolean operating_status; pump command is dimensionless, not percent.",
    `Displayed bindings: ${[...shownStations.value, ...shownEvidence.value].map((point) => `${point.label} (${point.role})`).join("; ")}.`,
    unplaced.value.length
      ? `Bindings with no schematic anchor: ${unplaced.value.join(", ")}.`
      : "",
    props.textAlternative || "",
  ]
    .filter(Boolean)
    .join(" "),
);
</script>
<template>
  <figure class="chilled-water-schematic">
    <p :id="`${uid}-hint`">
      Focus the diagram and use arrow keys to scroll on a small screen.
    </p>
    <div
      class="chilled-scroll"
      role="region"
      aria-label="Chilled-water diagram viewer"
      :aria-describedby="`${uid}-hint`"
      tabindex="0"
    >
      <svg
        viewBox="0 0 1100 740"
        role="img"
        :aria-labelledby="`${uid}-title`"
        :aria-describedby="`${uid}-description`"
      >
        <title :id="`${uid}-title`">
          Declared chilled-water boundary and separate operation evidence
        </title>
        <desc :id="`${uid}-description`">{{ description }}</desc>
        <g class="circuit">
          <path d="M300 205 H840 M840 275 H300" />
          <path d="M560 197 L575 205 L560 213 M575 267 L560 275 L575 283" />
          <rect x="45" y="175" width="255" height="130" rx="6" />
          <text x="172" y="220">Declared chilled-water</text>
          <text x="172" y="246">analysis boundary</text>
          <rect x="840" y="190" width="205" height="100" rx="6" />
          <text x="942" y="230">Loads</text>
          <text x="942" y="255">Illustrative only</text>
          <text x="610" y="182">Supply →</text>
          <text x="610" y="258">← Return</text>
        </g>
        <g
          v-for="point in shownStations"
          :id="`${uid}-${point.role}`"
          :key="point.role"
          :data-point-role="point.role"
          :class="[
            'binding',
            'temperature-station',
            { 'point-highlighted': highlighted === point.role },
          ]"
          :transform="`translate(385, ${point.y})`"
        >
          <title>{{ point.role }}: {{ point.label }}</title>
          <circle r="11" />
          <text :y="point.labelY">{{ point.label }}</text>
          <text :y="point.labelY + 23" class="detail">
            Qualified temperature binding
          </text>
        </g>
        <rect class="panel" x="35" y="380" width="1030" height="340" rx="6" />
        <text x="550" y="408">
          Separate logical equipment-scope evidence · no station positions
        </text>
        <g
          v-for="point in shownEvidence"
          :id="`${uid}-${point.role}`"
          :key="point.role"
          :data-point-role="point.role"
          :class="[
            'binding',
            'logical-evidence',
            { 'point-highlighted': highlighted === point.role },
          ]"
          :transform="`translate(${point.x}, ${point.y})`"
        >
          <title>{{ point.role }}: {{ point.label }}</title>
          <rect x="-157" y="-10" width="314" height="80" rx="4" />
          <text y="18">{{ point.label }}</text>
          <text y="43" class="detail">{{ point.detail }}</text>
        </g>
      </svg>
    </div>
    <figcaption>
      {{ registered ? "This diagram" : "This unregistered proposal" }}
      illustrates a declared analysis boundary, not an installed plant.
      Supply-leaving and return-entering temperature stations must describe that
      same boundary. The other seven bindings provide logical evidence; their
      tiles do not locate sensors, pumps, chillers, feeders or flow stations. No
      pump order, chiller-port or served-load topology is inferred. Unit labels
      belong to the explicitly selected input contract; no unit conversion is
      performed here.
    </figcaption>
    <details>
      <summary>Chilled-water diagram as text</summary>
      <p>{{ description }}</p>
    </details>
    <p v-if="unplaced.length" class="unplaced">
      Bindings without schematic anchors (location not defined):
      {{ unplaced.join(", ") }}
    </p>
  </figure>
</template>
<style scoped lang="scss">
.chilled-scroll {
  max-width: 100%;
  overflow: auto;
  border: 1px solid var(--oba-border);
  border-radius: 6px;
  &:focus-visible {
    outline: 3px solid var(--oba-brand-cyan);
    outline-offset: 2px;
  }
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
.circuit path {
  fill: none;
}
.panel {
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
