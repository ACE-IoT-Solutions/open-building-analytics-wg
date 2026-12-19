<script setup lang="ts">
import type { Rule } from "../lib/content";
import ChilledWaterDefinition from "./ChilledWaterDefinition.vue";
import AhuSchematic from "./AhuSchematic.vue";
import AircxDefinition from "./AircxDefinition.vue";
import ScheduleRuntimeDefinition from "./ScheduleRuntimeDefinition.vue";
import SourceProfileDetails from "./SourceProfileDetails.vue";
import SourceScreeningDetails from "./SourceScreeningDetails.vue";
import EconomizerFigures from "./EconomizerFigures.vue";
import ResetTrimDefinition from "./ResetTrimDefinition.vue";
import VpaccDefinition from "./VpaccDefinition.vue";
import UnitaryFigures from "./UnitaryFigures.vue";
import FanCoilDefinition from "./FanCoilDefinition.vue";
defineProps<{ rule: Rule; highlighted: string }>();
</script>
<template>
  <section
    v-if="rule.terminalSetbackPresentation"
    aria-label="Own-zone terminal setback context"
  >
    <p>{{ rule.terminalSetbackPresentation.readiness }}</p>
    <p>
      Use temperature and occupancy observations from the same zone, with their
      declared units, timestamps and occupancy meaning. The Python API retains
      its original column and parameter names.
    </p>
  </section>
  <section
    v-else-if="'zoneComfort' in rule.pipeline"
    aria-label="Commissioned zone comfort context"
  >
    <p>{{ rule.zoneComfortPresentation?.readiness }}</p>
    <p>
      Native logical binding keys map explicitly to local registry metadata.
      Unit1 numeric ratios, signal unions and opaque occupancy are distinct
      carriers. Headers do not establish that contract.
    </p>
  </section>
  <section
    v-else-if="'utilitySIAggregate' in rule.pipeline"
    aria-label="Utility multi-relation input context"
  >
    <p>
      History energy and power roles are optional. Provided energy is consumed
      directly at its timestamp, never as a cumulative-counter difference. Power
      is a separate forward-held fallback.
    </p>
    <ul>
      <li v-for="role in rule.roles.optional" :key="role.name">
        {{ role.name }} ({{ role.unit }}), optional history binding
      </li>
    </ul>
    <p>{{ rule.utilitySIPresentation?.readiness }}</p>
    <p>
      Utility interval amounts match exact timestamps; monthly amounts use
      supplied billing labels. No completeness or duration is inferred from
      headers or a zero proxy.
    </p>
  </section>
  <section
    v-else-if="'condenserWaterPrimary' in rule.pipeline"
    aria-label="Condenser-water measurement context"
  >
    <p>
      This source profile requires explicit equipment, proof and weather
      bindings. Declared SI roles and local unit choices do not establish a
      commissioned point map. Follow this rule's binding qualifications and
      limitations.
    </p>
    <p>{{ rule.applicability.limitations }}</p>
    <ol>
      <li
        v-for="step in rule.condenserWaterPresentation?.flow.steps"
        :key="step"
      >
        {{ step }}
      </li>
    </ol>
    <p>{{ rule.condenserWaterPresentation?.flow.disclosure }}</p>
  </section>
  <ChilledWaterDefinition
    v-else-if="'chilledWaterLowDelta' in rule.pipeline"
    :registered="true"
    :roles="[...rule.roles.required, ...rule.roles.optional]"
    :highlighted="highlighted"
    :text-alternative="rule.applicability.limitations"
    unit-context="Canonical SI role units"
  />
  <AircxDefinition
    v-else-if="rule.aircxPresentation"
    :rule="rule"
    :highlighted="highlighted"
  />
  <ScheduleRuntimeDefinition
    v-else-if="'scheduleRuntime' in rule.pipeline"
    :rule="rule"
  />
  <SourceProfileDetails
    v-else-if="rule.sourceProfile"
    :rule="rule"
    :profile="rule.sourceProfile"
    :highlighted="highlighted"
  />
  <SourceScreeningDetails
    v-else-if="'sourceScreening' in rule.pipeline"
    :rule="rule"
  />
  <section
    v-else-if="'economizerScreening' in rule.pipeline"
    aria-label="Economizer source context"
  >
    <p>
      These six draft screens use explicit equipment, passive weather and
      same-preheat-coil qualifications. Python and Rust provide native batch
      APIs; the implementation table records availability for each target.
    </p>
    <EconomizerFigures :figures="rule.economizerFigures || []" />
  </section>
  <ResetTrimDefinition v-else-if="'resetTrim' in rule.pipeline" :rule="rule" />
  <VpaccDefinition
    v-else-if="'vpacc' in rule.pipeline"
    :rule="rule"
    :highlighted="highlighted"
  />
  <FanCoilDefinition
    v-else-if="
      'unitary' in rule.pipeline && rule.pipeline.unitary.family === 'fcu'
    "
    :rule="rule"
    :highlighted="highlighted"
  />
  <section
    v-else-if="'unitary' in rule.pipeline"
    aria-label="Unitary equipment context"
  >
    <p>{{ rule.figureData.equipment.textAlternative }}</p>
    <UnitaryFigures :figures="rule.unitaryFigures || []" />
    <p>
      This draft uses its own unitary state and reporting policy. See the
      implementation table and profile workspaces for availability under each
      contract. The multi-zone AHU schematic and operating-state classifier do
      not apply to this page.
    </p>
  </section>
  <AhuSchematic
    v-else
    :roles="rule.figureData.equipment.highlightRoles"
    :text-alternative="rule.figureData.equipment.textAlternative"
    :highlighted="highlighted"
  />
</template>
