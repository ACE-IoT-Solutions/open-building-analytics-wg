<script setup lang="ts">
defineProps<{ status: string; revision?: number }>();
</script>
<template>
  <span class="badge"
    >{{ status }}<span v-if="revision"> · revision {{ revision }}</span></span
  >
</template>
