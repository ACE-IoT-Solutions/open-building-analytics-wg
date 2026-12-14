<script setup lang="ts">
import { computed } from "vue";
const props = defineProps<{
  roles: string[];
  highlighted: string;
  textAlternative?: string;
}>();
const hasMixingPoints = computed(() =>
  props.roles.some((role) =>
    [
      "mixed_air_temperature",
      "return_air_temperature",
      "outdoor_air_temperature_reference",
    ].includes(role),
  ),
);
const flowBindings = [
  "active_minimum_outdoor_air_volume_flow_rate_setpoint",
  "air_handling_unit_total_air_volume_flow_rate",
];
const hasFlowBindings = computed(() =>
  props.roles.some((role) => flowBindings.includes(role)),
);
const heatingControlBindings = [
  "discharge_air_temperature_setpoint",
  "heating_valve_position_command",
];
const hasHeatingControls = computed(() =>
  props.roles.some((role) => heatingControlBindings.includes(role)),
);
const anchors: Record<string, [number, number, string, number?, boolean?]> = {
  discharge_air_temperature_setpoint: [
    650,
    285,
    "Supply temperature target",
    undefined,
    true,
  ],
  heating_valve_position_command: [
    360,
    285,
    "Heating valve command",
    undefined,
    true,
  ],
  active_minimum_outdoor_air_volume_flow_rate_setpoint: [
    230,
    285,
    "Active minimum flow",
    undefined,
    true,
  ],
  air_handling_unit_total_air_volume_flow_rate: [
    600,
    285,
    "Actual AHU total flow",
    undefined,
    true,
  ],
  discharge_air_temperature: [680, 70, "Supply air (SAT)", 130],
  discharge_air_static_pressure: [680, 105, "Duct pressure"],
  discharge_air_static_pressure_setpoint: [680, 215, "Pressure target"],
  supply_fan_speed_command: [530, 215, "Fan command"],
  supply_fan_operating_status: [530, 60, "Fan run proof"],
  operating_state: [310, 215, "Operating state"],
  zone_group_mode_last_changed_at: [310, 60, "Latest zone-group mode change"],
  sensor_value: [680, 105, "Sensor value"],
  mixed_air_temperature: [285, 70, "Mixed air", 130],
  return_air_temperature: [115, 70, "Return air", 25],
  outdoor_air_temperature_reference: [85, 225, "Outdoor reference", 130],
};
</script>
<template>
  <figure>
    <div
      class="diagram-scroll"
      role="region"
      aria-label="Air handler diagram viewer"
      aria-describedby="ahu-scroll-instructions"
      tabindex="0"
    >
      <svg
        :viewBox="`0 0 860 ${hasFlowBindings || hasHeatingControls ? 340 : 290}`"
        role="img"
        aria-labelledby="ahu-title ahu-description"
      >
        <title id="ahu-title">Air handler signal locations</title>
        <desc v-if="textAlternative" id="ahu-description">
          {{ textAlternative }}
        </desc>
        <desc v-else id="ahu-description">
          Outdoor air passes a damper, filter, coil and supply fan before
          entering the supply duct. Fan proof and command connect to the fan.
          Duct pressure sensing and its target connect downstream. Operating
          state is controller information.
        </desc>
        <defs>
          <marker
            id="flow-arrow"
            viewBox="0 0 10 10"
            refX="8"
            refY="5"
            markerWidth="5"
            markerHeight="5"
            orient="auto-start-reverse"
          >
            <path d="M0 0 L10 5 L0 10 Z" fill="currentColor" />
          </marker>
        </defs>
        <path
          d="M35 95 H800 V165 H35"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
        />
        <path
          v-if="hasMixingPoints"
          d="M35 25 H215 V95"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
          marker-end="url(#flow-arrow)"
        />
        <path
          d="M55 130 H130 M720 130 H790"
          stroke="currentColor"
          stroke-width="3"
          marker-end="url(#flow-arrow)"
        />
        <path
          d="M165 100 L195 160 M195 100 L165 160"
          stroke="currentColor"
          stroke-width="3"
        />
        <path
          d="M245 100 L255 115 L245 130 L255 145 L245 160"
          fill="none"
          stroke="currentColor"
          stroke-width="3"
        />
        <rect
          x="325"
          y="100"
          width="75"
          height="60"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
        />
        <path
          d="M335 145 L390 110 M335 155 L390 120"
          stroke="var(--oba-brand-orange)"
          stroke-width="3"
        />
        <circle
          cx="530"
          cy="130"
          r="30"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
        />
        <path d="M510 112 L550 130 L510 148 Z" fill="currentColor" />
        <g fill="currentColor" font-size="13" text-anchor="middle">
          <text x="80" y="190">Outdoor air</text>
          <text x="180" y="190">Damper</text>
          <text x="250" y="190">Filter</text>
          <text x="360" y="190">Coil</text>
          <text x="530" y="190">Supply fan</text>
          <text x="750" y="190">Supply duct</text>
        </g>
        <g
          v-for="role in roles"
          :id="`point-${role}`"
          :key="role"
          :class="{ 'point-highlighted': highlighted === role }"
        >
          <template v-if="anchors[role]">
            <line
              v-if="!anchors[role][4]"
              :x1="anchors[role][0]"
              :x2="anchors[role][0]"
              :y1="anchors[role][1]"
              :y2="anchors[role][3] ?? 130"
              stroke="var(--oba-brand-orange)"
              stroke-dasharray="4 3"
            />
            <rect
              v-if="heatingControlBindings.includes(role)"
              :x="anchors[role][0] - 9"
              :y="anchors[role][1] - 9"
              width="18"
              height="18"
              rx="3"
              fill="var(--oba-brand-orange)"
              stroke="currentColor"
            />
            <circle
              v-else
              :cx="anchors[role][0]"
              :cy="anchors[role][1]"
              r="9"
              fill="var(--oba-brand-orange)"
              stroke="currentColor"
            />
            <text
              :x="anchors[role][0]"
              :y="anchors[role][1] + (anchors[role][1] < 130 ? -18 : 24)"
              text-anchor="middle"
              fill="currentColor"
              font-size="12"
            >
              {{ anchors[role][2] }}
            </text>
          </template>
        </g>
      </svg>
    </div>
    <figcaption>
      Illustrative point locations; verify the actual installation and point
      mapping before assessment.
      <span id="ahu-scroll-instructions"
        >On small screens, scroll horizontally, or focus the diagram and use the
        left/right arrow keys.</span
      >
      <span v-if="hasMixingPoints"
        >The outdoor reference may be local or shared; its dashed link
        identifies a data binding, not a mounting location.</span
      >
      <span v-if="hasFlowBindings">
        Active minimum flow is a controller binding, not a physical damper
        minimum or setpoint-limit sensor. Actual total flow requires an own-AHU
        station or a complete, time-aligned sum of served terminal flows. These
        two external bindings do not assert sensor mounting locations.
      </span>
      <span v-if="hasHeatingControls">
        Square markers identify the current own-AHU controller setpoints or
        commands required by this rule. They are controller bindings, not
        physical temperature or valve-position feedback sensors.
      </span>
    </figcaption>
  </figure>
</template>
<style scoped lang="scss">
.diagram-scroll {
  width: 100%;
  max-width: 100%;
  overflow-x: auto;
  overscroll-behavior-inline: contain;
  svg {
    display: block;
    min-width: 860px;
  }
}

.point-highlighted {
  filter: drop-shadow(0 0 5px var(--oba-brand-orange));
  circle,
  rect {
    stroke-width: 4;
  }
}
figcaption {
  font-size: 0.85rem;
}
</style>
