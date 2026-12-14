<script setup lang="ts">
import { computed } from "vue";
const props = defineProps<{
  value: number;
  unit: string;
  imperial?: boolean;
}>();
const display = computed(() => {
  if (props.imperial && props.unit === "m³/s")
    return `${(props.value * (60 / 0.3048 ** 3)).toFixed(1)} cfm`;
  if (props.imperial && props.unit === "Pa")
    return `${(props.value / 249.08891).toFixed(3)} in. w.g.`;
  if (props.imperial && props.unit === "°C")
    return `${(props.value * 1.8 + 32).toFixed(1)} °F`;
  if (props.imperial && props.unit === "K")
    return `${(props.value * 1.8).toFixed(1)} °F difference`;
  return props.unit === "1"
    ? String(props.value)
    : `${props.value} ${props.unit}`;
});
</script>
<template>
  <span>{{ display }}</span>
</template>
