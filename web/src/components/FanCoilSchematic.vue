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
  kind: "measurement" | "command" | "status" | "history";
};
const points: Point[] = [
  {
    role: "fan_coil_return_air_temperature",
    label: "Own return air",
    x: 75,
    y: 95,
    kind: "measurement",
  },
  {
    role: "fan_coil_discharge_air_temperature",
    label: "Own discharge air",
    x: 800,
    y: 95,
    kind: "measurement",
  },
  {
    role: "fan_coil_cooling_valve_position_command",
    label: "Cooling command",
    x: 165,
    y: 335,
    kind: "command",
  },
  {
    role: "fan_coil_heating_valve_position_command",
    label: "Heating command",
    x: 410,
    y: 335,
    kind: "command",
  },
  {
    role: "fan_coil_discharge_air_temperature_setpoint",
    label: "Active discharge target",
    x: 670,
    y: 335,
    kind: "command",
  },
  {
    role: "unitary_equipment_operating_status",
    label: "Own operating status",
    x: 165,
    y: 420,
    kind: "status",
  },
  {
    role: "unitary_alarm_suppression_status",
    label: "Alarm suppression",
    x: 410,
    y: 420,
    kind: "status",
  },
  {
    role: "zone_group_mode_last_changed_at",
    label: "Group mode change time",
    x: 670,
    y: 420,
    kind: "history",
  },
];
const shown = computed(() =>
  points.filter((point) => props.roles.includes(point.role)),
);
const unplaced = computed(() =>
  props.roles.filter((role) => !points.some((point) => point.role === role)),
);
const uid = `fcu-${useId()}`;
const description = computed(() =>
  [
    "The identified fan-coil unit has a fan and explicitly declared installed or absent hydronic paths.",
    "The arrangement is illustrative; actual fan order and sensor stations require commissioning.",
    "Circles mark air-temperature observations; squares mark supplied commands, status and group-history evidence.",
    `Displayed bindings: ${shown.value.map((point) => `${point.label} (${point.role})`).join("; ")}.`,
    props.textAlternative || "",
  ]
    .filter(Boolean)
    .join(" "),
);
</script>

<template>
  <figure class="fcu-schematic">
    <div
      class="fcu-scroll"
      role="region"
      aria-label="Fan-coil diagram viewer"
      :aria-describedby="`${uid}-hint`"
      tabindex="0"
    >
      <svg
        viewBox="0 0 900 500"
        role="img"
        :aria-labelledby="`${uid}-title ${uid}-description`"
      >
        <title :id="`${uid}-title`">
          Fan-coil unit and declared signal bindings
        </title>
        <desc :id="`${uid}-description`">{{ description }}</desc>
        <defs>
          <marker
            :id="`${uid}-arrow`"
            viewBox="0 0 10 10"
            refX="8"
            refY="5"
            markerWidth="5"
            markerHeight="5"
            orient="auto"
          >
            <path d="M0 0 L10 5 L0 10 Z" class="arrow-head" />
          </marker>
        </defs>
        <rect x="130" y="110" width="610" height="115" rx="6" class="panel" />
        <path
          d="M25 160 H210 M610 160 H865"
          class="flow"
          :marker-end="`url(#${uid}-arrow)`"
        />
        <circle cx="270" cy="160" r="32" class="outline" />
        <path
          d="M270 160 Q242 136 270 130 Q293 134 270 160 Q297 180 278 190 Q259 194 270 160 Q238 170 242 150 Q246 139 270 160"
          class="fan"
        />
        <rect x="355" y="125" width="90" height="65" class="conditional" />
        <path d="M365 175 L430 140 M375 180 L435 150" class="cooling" />
        <rect x="505" y="125" width="90" height="65" class="conditional" />
        <path d="M515 175 L580 140 M525 180 L585 150" class="heating" />
        <text x="270" y="210" text-anchor="middle">Fan</text>
        <text x="400" y="210" text-anchor="middle">Cooling, if installed</text>
        <text x="550" y="210" text-anchor="middle">Heating, if installed</text>
        <text x="450" y="250" text-anchor="middle">
          Own unit · illustrative internal arrangement
        </text>
        <rect x="30" y="280" width="840" height="200" rx="6" class="panel" />
        <text x="450" y="305" text-anchor="middle">
          Explicit controls, status and served-group history
        </text>
        <g
          v-for="point in shown"
          :id="`${uid}-point-${point.role}`"
          :key="point.role"
          :data-point-role="point.role"
          :data-binding-kind="point.kind"
          :class="{ 'point-highlighted': highlighted === point.role }"
        >
          <title>
            {{ point.label }}: {{ point.role }}; {{ point.kind }} binding
          </title>
          <line
            v-if="point.kind === 'measurement'"
            :x1="point.x"
            :x2="point.x"
            :y1="point.y + 9"
            y2="160"
            class="signal-link"
          />
          <circle
            v-if="point.kind === 'measurement'"
            :cx="point.x"
            :cy="point.y"
            r="9"
            class="point"
          />
          <rect
            v-else
            :x="point.x - 9"
            :y="point.y - 10"
            width="18"
            height="20"
            rx="3"
            class="point"
          />
          <text
            :x="point.x"
            :y="point.y + (point.kind === 'measurement' ? -20 : 32)"
            text-anchor="middle"
          >
            {{ point.label }}
          </text>
        </g>
      </svg>
    </div>
    <figcaption>
      Confirm the actual fan-coil unit, air path and each binding. Dashed coil
      boxes show potential hydronic paths; their installed or absent status is
      declared separately. Return-air evidence belongs to this unit and cannot
      be inferred from a room or zone temperature. Squares identify supplied
      control, status and history inputs.
      <span :id="`${uid}-hint`"
        >On small screens, scroll horizontally or focus the viewer and use the
        left and right arrow keys.</span
      >
    </figcaption>
    <ul v-if="unplaced.length" aria-label="Bindings without schematic anchors">
      <li v-for="role in unplaced" :key="role">
        <code>{{ role }}</code>: schematic location not defined.
      </li>
    </ul>
  </figure>
</template>

<style scoped lang="scss">
.fcu-schematic {
  margin: 1rem 0;
}
.fcu-scroll {
  max-width: 100%;
  overflow-x: auto;
  overscroll-behavior-inline: contain;
  svg {
    display: block;
    min-width: 900px;
    width: 100%;
  }
  text {
    fill: var(--oba-text);
    font-size: 13px;
  }
  .outline,
  .flow,
  .signal-link,
  .fan {
    fill: none;
    stroke: var(--oba-text);
    stroke-width: 2;
  }
  .signal-link {
    stroke-dasharray: 4 3;
  }
  .panel {
    fill: var(--oba-bg-panel);
    stroke: var(--oba-text);
  }
  .conditional {
    fill: none;
    stroke: var(--oba-text);
    stroke-dasharray: 4 3;
  }
  .cooling {
    fill: none;
    stroke: var(--oba-brand-cyan);
    stroke-width: 3;
  }
  .heating {
    fill: none;
    stroke: var(--oba-brand-orange);
    stroke-width: 3;
  }
  .arrow-head {
    fill: var(--oba-text);
  }
  .point {
    fill: var(--oba-brand-orange);
    stroke: var(--oba-text);
    stroke-width: 2;
  }
  .point-highlighted .point {
    stroke-width: 5;
  }
}
figcaption {
  font-size: 0.85rem;
}
</style>
