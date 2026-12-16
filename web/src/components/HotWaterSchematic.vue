<script setup lang="ts">
import { computed, useId } from "vue";
const props = defineProps<{
  roles: string[];
  highlighted?: string;
  textAlternative?: string;
}>();
type Point = {
  role: string;
  label: string;
  x: number;
  y: number;
  kind: "observation" | "command" | "target" | "qualification";
};
const points: Point[] = [
  {
    role: "aircx_supply_water_temperature_cohort",
    label: "Supply temperature cohort",
    x: 380,
    y: 70,
    kind: "observation",
  },
  {
    role: "aircx_hot_water_pressure_cohort",
    label: "Loop pressure cohort",
    x: 710,
    y: 70,
    kind: "observation",
  },
  {
    role: "aircx_return_water_temperature_cohort",
    label: "Return temperature cohort",
    x: 380,
    y: 350,
    kind: "observation",
  },
  {
    role: "aircx_pump_command_cohort",
    label: "Pump command cohort",
    x: 710,
    y: 350,
    kind: "command",
  },
  {
    role: "aircx_supply_water_temperature_target_cohort",
    label: "Supply temperature targets",
    x: 190,
    y: 465,
    kind: "target",
  },
  {
    role: "aircx_hot_water_pressure_target_cohort",
    label: "Loop pressure targets",
    x: 510,
    y: 465,
    kind: "target",
  },
  {
    role: "aircx_outdoor_air_temperature_cohort",
    label: "Outdoor temperature cohort",
    x: 820,
    y: 465,
    kind: "observation",
  },
  {
    role: "aircx_operation_evidence",
    label: "Operation qualification",
    x: 510,
    y: 565,
    kind: "qualification",
  },
];
const shown = computed(() =>
  points.filter((point) => props.roles.includes(point.role)),
);
const unplaced = computed(() =>
  props.roles.filter((role) => !points.some((point) => point.role === role)),
);
const uid = `hot-water-${useId()}`;
const description = computed(() =>
  [
    "Illustrative heating circuit: heat supply sends water to heating loads; return water passes a pump.",
    "Actual topology, station boundaries and member ownership require commissioning.",
    "Repeated marks identify a commissioned cohort, not a member count or one physical sensor.",
    "Dashed links indicate cohort responsibility, not sensor stations. Targets and operation qualification are supplied evidence.",
    `Displayed bindings: ${shown.value.map((point) => `${point.label} (${point.role})`).join("; ")}.`,
    props.textAlternative || "",
  ]
    .filter(Boolean)
    .join(" "),
);
</script>
<template>
  <figure class="hot-water-schematic">
    <p :id="`${uid}-hint`">
      Focus the diagram and use the arrow keys to scroll on a small screen.
    </p>
    <div
      class="water-scroll"
      role="region"
      aria-label="Hot-water diagram viewer"
      :aria-describedby="`${uid}-hint`"
      tabindex="0"
    >
      <svg
        viewBox="0 0 1000 640"
        role="img"
        :aria-labelledby="`${uid}-title`"
        :aria-describedby="`${uid}-description`"
      >
        <title :id="`${uid}-title`">
          Hot-water loop and commissioned cohorts
        </title>
        <desc :id="`${uid}-description`">{{ description }}</desc>
        <g class="plant">
          <path d="M200 190 V145 H800 V190 M800 250 V280 H200 V250" />
          <path d="M520 137 L535 145 L520 153 M465 272 L450 280 L465 288" />
          <rect x="100" y="190" width="200" height="60" rx="6" />
          <text x="200" y="226">Heat supply</text>
          <rect x="700" y="190" width="200" height="60" rx="6" />
          <text x="800" y="226">Heating loads</text>
          <circle cx="590" cy="280" r="24" />
          <path d="M600 267 L573 280 L600 293 Z" />
          <text x="590" y="322">Illustrative pump</text>
          <text x="500" y="180">Supply →</text>
          <text x="400" y="260">← Return</text>
        </g>
        <g class="cohort-links" aria-hidden="true">
          <path
            d="M380 105 V145 M710 105 V145 M380 280 V325 M615 280 L710 325"
          />
        </g>
        <g
          v-for="point in shown"
          :key="point.role"
          :data-point-role="point.role"
          :class="[
            'water-point',
            { 'point-highlighted': highlighted === point.role },
          ]"
          :transform="`translate(${point.x}, ${point.y})`"
        >
          <title>{{ point.role }}: {{ point.label }}</title>
          <g v-if="point.kind === 'observation'" class="observation">
            <circle cx="-10" cy="0" r="9" />
            <circle cx="0" cy="-4" r="9" />
            <circle cx="10" cy="0" r="9" />
          </g>
          <g v-else-if="point.kind === 'qualification'">
            <path d="M0 -14 L18 0 L0 14 L-18 0 Z" />
          </g>
          <g v-else :class="point.kind">
            <rect x="-19" y="-8" width="16" height="16" />
            <rect x="-8" y="-13" width="16" height="16" />
            <rect x="3" y="-8" width="16" height="16" />
          </g>
          <text y="32">{{ point.label }}</text>
          <text y="53" class="binding-kind">
            {{
              point.kind === "qualification"
                ? "Supplied evidence"
                : point.kind === "target"
                  ? "When supplied"
                  : "Fixed ordered members"
            }}
          </text>
        </g>
      </svg>
    </div>
    <figcaption>
      Repeated marks identify cohorts, not member counts. Every commissioned
      member retains its hardware identity, column, provenance and its cohort's
      declared unit; missing members never shrink the denominator. The heat
      source and pipe arrangement are illustrative. No boiler type, pump order,
      pressure measurement boundary or physical sensor station is inferred here.
    </figcaption>
    <details>
      <summary>Hot-water diagram as text</summary>
      <p>{{ description }}</p>
    </details>
    <p v-if="unplaced.length" class="unplaced">
      Bindings without schematic anchors (schematic location not defined):
      {{ unplaced.join(", ") }}
    </p>
  </figure>
</template>
<style scoped lang="scss">
.water-scroll {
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
  font-size: 17px;
  text-anchor: middle;
}
path,
rect,
circle {
  stroke: currentColor;
  stroke-width: 2;
  fill: var(--oba-bg-panel);
}
.plant > path,
.cohort-links path {
  fill: none;
}
.cohort-links {
  stroke-dasharray: 4 5;
  opacity: 0.6;
}
.water-point {
  .binding-kind {
    font-size: 14px;
  }
  .target {
    stroke-dasharray: 3 2;
  }
  &.point-highlighted {
    color: var(--oba-brand-cyan);
    path,
    rect,
    circle {
      stroke-width: 4;
    }
    text {
      font-weight: 700;
    }
  }
}
figcaption {
  margin-top: 0.75rem;
}
.unplaced {
  overflow-wrap: anywhere;
}
</style>
