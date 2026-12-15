<script setup lang="ts">
import type { Rule } from "../lib/generated/cards";
import LogicDiagram from "./LogicDiagram.vue";
defineProps<{ figures: NonNullable<Rule["economizerFigures"]> }>();
</script>
<template>
  <figure v-for="figure in figures" :key="figure.id">
    <figcaption>{{ figure.title }} · original OBA teaching diagram</figcaption>
    <LogicDiagram
      :graph="figure.graph"
      :viewer-id="`economizer-${figure.id}`"
      :viewer-label="`${figure.title} diagram viewer`"
    />
    <details>
      <summary>Original Mermaid source</summary>
      <pre>{{ figure.source }}</pre>
    </details>
  </figure>
</template>
