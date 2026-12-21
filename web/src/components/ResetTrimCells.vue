<script setup lang="ts">
defineProps<{ cells: string[] }>();
</script>
<template>
  <td v-for="(text, column) in cells" :key="column">{{ text }}</td>
</template>
<style scoped lang="scss">
td {
  padding: 0.35rem;
  text-align: left;
  white-space: nowrap;
  font: inherit;
}
td::before {
  content: "\00a0";
  display: inline-block;
  width: 0;
}
</style>
