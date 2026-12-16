<script setup lang="ts">
import { computed, ref, watch } from "vue";
import type { Rule } from "../lib/content";
import DeclaredRoleBindings from "./DeclaredRoleBindings.vue";
import HotWaterSchematic from "./HotWaterSchematic.vue";
const props = defineProps<{ rule: Rule; highlighted?: string }>();
const selected = ref("");
watch(
  () => props.rule.id,
  () => {
    selected.value = "";
  },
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
  <section aria-label="Hot-water cohort schematic">
    <HotWaterSchematic
      :roles="roles.map((role) => role.name)"
      :highlighted="selected || highlighted || ''"
      :text-alternative="rule.figureData.equipment.textAlternative"
    />
    <DeclaredRoleBindings
      v-model="selected"
      :roles="roles"
      caption="Declared AIRCx roles and contract units; commissioning remains required"
      conditional-label="when supplied"
    />
    <p>
      Targets participate only when explicitly supplied under the selected
      contract. A target cohort is separate from its observation cohort. Pump
      commands use the card's declared percent unit. Bind members in the
      cohort's declared contract unit, retaining any upstream unit conversion in
      commissioning provenance.
    </p>
  </section>
</template>
