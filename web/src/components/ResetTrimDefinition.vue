<script setup lang="ts">
import type { Rule } from "../lib/content";
import LogicDiagram from "./LogicDiagram.vue";
defineProps<{ rule: Rule }>();
</script>
<template>
  <aside aria-label="RESET/TRIM source profile context">
    <h3>Own AHU, retrospective source profile</h3>
    <p>
      RESET uses the own discharge temperature setpoint and own intake
      temperature. TRIM uses measured discharge static pressure and an
      already-derived numeric request count. Measured SAT, weather temperature
      and static setpoint do not substitute for these roles. A source false
      result, elapsed coverage or NULL summary does not establish equipment
      health.
    </p>
    <figure v-for="figure in rule.resetTrimFigures || []" :key="figure.id">
      <figcaption>
        {{ figure.title }} · original OBA teaching diagram
      </figcaption>
      <LogicDiagram
        :graph="figure.graph"
        :viewer-id="`${rule.id}-${figure.id}`"
        :viewer-label="`${figure.title} viewer`"
      />
      <details>
        <summary>Original Mermaid source</summary>
        <pre>{{ figure.source }}</pre>
      </details>
    </figure>
  </aside>
</template>
