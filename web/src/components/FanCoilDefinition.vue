<script setup lang="ts">
import { computed, ref } from "vue";
import type { Rule } from "../lib/content";
import DeclaredRoleBindings from "./DeclaredRoleBindings.vue";
import FanCoilSchematic from "./FanCoilSchematic.vue";
import UnitaryFigures from "./UnitaryFigures.vue";

const props = defineProps<{ rule: Rule; highlighted?: string }>();
const selectedRole = ref("");
const activeRole = computed(
  () => selectedRole.value || props.highlighted || "",
);
const roles = computed(() => [
  ...props.rule.roles.required.map((role) => ({ ...role, conditional: false })),
  ...(props.rule.roles.optional || []).map((role) => ({
    ...role,
    conditional: true,
  })),
]);
</script>

<template>
  <section aria-label="Fan-coil equipment context">
    <p>
      Identify the own fan-coil unit and declare each hydronic path as installed
      or absent. An installed path needs its command evidence. A missing command
      sample does not establish structural absence. Return-air sensor absence
      and a missing return-air sample have distinct effects on dependent rules.
    </p>
    <FanCoilSchematic
      :roles="rule.figureData.equipment.highlightRoles"
      :highlighted="activeRole"
      :text-alternative="rule.figureData.equipment.textAlternative"
    />
    <DeclaredRoleBindings v-model="selectedRole" :roles="roles" />
    <p>
      Operating status, alarm reportability and served-group mode history are
      explicit evidence. The implementation table and profile workspaces record
      availability under each contract. These educational screening rules
      require commissioning and field validation for operational use.
    </p>
    <UnitaryFigures :figures="rule.unitaryFigures || []" />
  </section>
</template>
