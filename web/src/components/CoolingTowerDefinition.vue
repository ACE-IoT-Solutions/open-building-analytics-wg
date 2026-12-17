<script setup lang="ts">
import { computed, ref, watch } from "vue";
import CoolingTowerSchematic from "./CoolingTowerSchematic.vue";
import DeclaredRoleBindings from "./DeclaredRoleBindings.vue";
const props = defineProps<{
  bindings: { name: string; sourceRole: string; unit: string }[];
  unitContext: string;
  highlighted?: string;
  textAlternative?: string;
}>();
const selected = ref<string>();
const effective = computed(() => selected.value ?? props.highlighted ?? "");
watch(
  () => props.bindings,
  () => {
    selected.value = undefined;
  },
);
</script>
<template>
  <section aria-label="Cooling-tower source-intake measurement context">
    <p>
      Unregistered source-intake bindings only. These local names are not global
      canonical roles or a public input contract. Educational screening requires
      independent commissioning and field validation.
    </p>
    <CoolingTowerSchematic
      :bindings="bindings"
      :highlighted="effective"
      :text-alternative="textAlternative"
    />
    <DeclaredRoleBindings
      :model-value="effective"
      :roles="bindings"
      :caption="`Local CW intake bindings · ${unitContext}`"
      @update:model-value="selected = $event"
    />
    <button type="button" @click="selected = ''">Clear role highlight</button>
    <p role="status">
      {{
        effective
          ? `Highlighted local binding: ${effective}`
          : "No local binding highlighted."
      }}
    </p>
  </section>
</template>
