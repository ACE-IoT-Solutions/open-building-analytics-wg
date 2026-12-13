<script setup lang="ts">
defineProps<{ term: string }>();
</script>
<template>
  <a :href="`#glossary/${term}`"
    ><slot>{{ term }}</slot></a
  >
</template>
