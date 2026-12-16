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
  kind: "signal" | "controller" | "reference";
};
const points: Point[] = [
  {
    role: "terminal_air_volume_flow_rate",
    label: "Terminal airflow",
    x: 175,
    y: 75,
    kind: "signal",
  },
  {
    role: "terminal_active_air_volume_flow_rate_setpoint",
    label: "Active airflow target",
    x: 120,
    y: 275,
    kind: "controller",
  },
  {
    role: "terminal_occupied_operation_status",
    label: "Occupied truth",
    x: 200,
    y: 350,
    kind: "controller",
  },
  {
    role: "terminal_reheat_position_command",
    label: "Reheat command",
    x: 285,
    y: 275,
    kind: "controller",
  },
  {
    role: "terminal_reheat_entering_air_temperature_reference",
    label: "Entering air reference",
    x: 485,
    y: 285,
    kind: "reference",
  },
  {
    role: "terminal_reheat_leaving_air_temperature_reference",
    label: "Leaving air reference",
    x: 665,
    y: 285,
    kind: "reference",
  },
  {
    role: "zone_air_temperature",
    label: "Zone temperature",
    x: 910,
    y: 110,
    kind: "signal",
  },
  {
    role: "zone_heating_temperature_setpoint",
    label: "Heating target",
    x: 825,
    y: 285,
    kind: "controller",
  },
  {
    role: "zone_cooling_temperature_setpoint",
    label: "Cooling target",
    x: 1000,
    y: 285,
    kind: "controller",
  },
];
const shown = computed(() =>
  points.filter((point) => props.roles.includes(point.role)),
);
const unplaced = computed(() =>
  props.roles.filter((role) => !points.some((point) => point.role === role)),
);
const reheat = computed(() =>
  props.roles.some((role) => role.startsWith("terminal_reheat_")),
);
const uid = `terminal-${useId()}`;
const description = computed(() =>
  [
    "An explicitly identified terminal supplies its declared served zone.",
    reheat.value
      ? "The reheat channel concerns the terminal's own qualified thermal path."
      : "This view does not declare reheat hardware.",
    "Squares identify controller evidence; REF badges identify qualified air references without asserting exact sensor ports.",
    `Displayed bindings: ${shown.value.map((point) => `${point.label} (${point.role})`).join("; ")}.`,
    props.textAlternative || "",
  ]
    .filter(Boolean)
    .join(" "),
);
</script>

<template>
  <figure class="terminal-schematic">
    <div
      class="terminal-scroll"
      role="region"
      aria-label="Terminal diagram viewer"
      :aria-describedby="`${uid}-hint`"
      tabindex="0"
    >
      <svg
        viewBox="0 0 1100 430"
        role="img"
        :aria-labelledby="`${uid}-title ${uid}-description`"
      >
        <title :id="`${uid}-title`">
          Terminal and served-zone signal bindings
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
        <path d="M35 100 H735 V160 H35" class="outline" />
        <path
          d="M50 130 H110 M610 130 H760"
          class="flow"
          :marker-end="`url(#${uid}-arrow)`"
        />
        <path d="M220 105 L250 155 M250 105 L220 155" class="outline" />
        <text x="235" y="190" text-anchor="middle">
          Terminal airflow control
        </text>
        <g v-if="reheat" aria-label="Illustrative own-terminal reheat path">
          <rect x="465" y="105" width="90" height="50" class="outline" />
          <path d="M475 145 L545 115 M485 150 L550 125" class="coil" />
          <text x="510" y="190" text-anchor="middle">Own reheat path</text>
        </g>
        <rect x="770" y="55" width="280" height="150" rx="6" class="panel" />
        <text x="910" y="175" text-anchor="middle">Declared served zone</text>
        <rect x="25" y="230" width="350" height="175" rx="6" class="panel" />
        <text x="200" y="250" text-anchor="middle">Controller bindings</text>
        <g v-if="reheat">
          <rect x="390" y="230" width="350" height="175" rx="6" class="panel" />
          <text x="565" y="250" text-anchor="middle">
            Qualified air reference bindings
          </text>
          <text x="565" y="360" text-anchor="middle">
            Actual stations and path declared externally
          </text>
        </g>
        <g v-if="roles.some((role) => role.startsWith('zone_'))">
          <rect x="755" y="230" width="320" height="175" rx="6" class="panel" />
          <text x="915" y="250" text-anchor="middle">Active zone targets</text>
        </g>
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
            v-if="point.role === 'terminal_air_volume_flow_rate'"
            :x1="point.x"
            :x2="point.x"
            :y1="point.y + 9"
            y2="100"
            class="signal-link"
          />
          <circle
            v-if="point.kind === 'signal'"
            :cx="point.x"
            :cy="point.y"
            r="9"
            class="point"
          />
          <rect
            v-else
            :x="point.x - (point.kind === 'reference' ? 21 : 9)"
            :y="point.y - 10"
            :width="point.kind === 'reference' ? 42 : 18"
            height="20"
            rx="3"
            class="point"
          />
          <text
            v-if="point.kind === 'reference'"
            :x="point.x"
            :y="point.y + 4"
            text-anchor="middle"
            class="reference-label"
          >
            REF
          </text>
          <text
            :x="point.x"
            :y="point.y + (point.kind === 'signal' ? -20 : 32)"
            text-anchor="middle"
          >
            {{ point.label }}
          </text>
        </g>
      </svg>
    </div>
    <figcaption>
      Illustrative layout; verify the actual terminal, served zone and each
      binding. Controller targets and occupied truth are supplied evidence. REF
      badges do not assert exact coil ports or authorize substituting nearby
      sensors.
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
.terminal-schematic {
  margin: 1rem 0;
}
.terminal-scroll {
  max-width: 100%;
  overflow-x: auto;
  overscroll-behavior-inline: contain;
  svg {
    display: block;
    min-width: 1000px;
    width: 100%;
  }
  text {
    fill: var(--oba-text);
    font-size: 13px;
  }
  .outline,
  .flow,
  .signal-link {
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
  .coil {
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
  .reference-label {
    fill: var(--oba-bg);
    font-size: 12px;
  }
  .point-highlighted .point {
    stroke-width: 5;
  }
}
figcaption {
  font-size: 0.85rem;
}
</style>
