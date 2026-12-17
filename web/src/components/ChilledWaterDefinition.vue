<script setup lang="ts">
import { computed, ref, watch } from "vue";
import ChilledWaterSchematic from "./ChilledWaterSchematic.vue";
import DeclaredRoleBindings from "./DeclaredRoleBindings.vue";
const props = defineProps<{
  roles: { name: string; unit: string }[];
  highlighted?: string;
  textAlternative?: string;
  unitContext: string;
  registered?: boolean;
}>();
const selected = ref<string>();
const effective = computed(() => selected.value ?? props.highlighted ?? "");
watch(
  () => props.roles,
  () => {
    selected.value = undefined;
  },
);
</script>
<template>
  <section
    :aria-label="
      registered
        ? 'Chilled-water measurement context'
        : 'Unregistered chilled-water proposal diagram'
    "
  >
    <p v-if="!registered">
      Proposed contract only: these roles are not registered or a live rule
      capability. Educational screening context requires independent
      commissioning and field validation.
    </p>
    <p v-else>
      This draft screens an explicitly qualified water boundary. Consult the
      implementation table for availability. Educational screening requires
      independent commissioning and field validation.
    </p>
    <ChilledWaterSchematic
      :registered="registered"
      :roles="roles.map((role) => role.name)"
      :highlighted="effective"
      :text-alternative="textAlternative"
    />
    <DeclaredRoleBindings
      :model-value="effective"
      :roles="roles"
      :caption="`${registered ? 'CHW' : 'Proposed CHW'} bindings · ${unitContext}; units supplied by the selected contract`"
      @update:model-value="selected = $event"
    />
    <button type="button" @click="selected = ''">Clear role highlight</button>
    <p role="status">
      {{
        effective
          ? `Highlighted ${registered ? "binding" : "proposed binding"}: ${effective}`
          : `No ${registered ? "binding" : "proposed binding"} highlighted.`
      }}
    </p>
    <p>
      All {{ registered ? "declared" : "proposed" }} status indicators are
      numeric dimensionless evidence, distinct from the Boolean operating_status
      role. Pump command is dimensionless, not a percentage. Source and
      canonical input units remain separate explicit contract choices.
    </p>
  </section>
</template>
