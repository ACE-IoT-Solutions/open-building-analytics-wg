<script setup lang="ts">
import type { Rule } from "../lib/content";
import HotWaterDefinition from "./HotWaterDefinition.vue";
defineProps<{ rule: Rule; highlighted?: string }>();
</script>
<template>
  <section
    v-if="rule.aircxPresentation"
    aria-label="Completed-window policy and qualified cohorts"
  >
    <p>{{ rule.figureData.equipment.textAlternative }}</p>
    <HotWaterDefinition
      v-if="rule.equipment.includes('hot-water-loop')"
      :rule="rule"
      :highlighted="highlighted"
    />
    <p>{{ rule.aircxPresentation.sourceScope }}</p>
    <p v-if="rule.implementations.rust.status === 'not_implemented'">
      All native implementations are unavailable. These draft definitions
      preserve completed-window and local-date screening outcomes; they do not
      produce per-row raw/confirmed alarms or fault-duration summaries.
    </p>
    <p v-else>
      Native Python and Rust assessment uses the separate completed-window APIs;
      the browser runs Rust in its dedicated worker below. Language availability
      follows the implementation table; these screens do not produce per-row
      raw/confirmed alarms or fault-duration summaries.
    </p>
    <p>
      Each commissioned cohort has a fixed, ordered member inventory. Every
      required member participates; a missing member never shrinks the mean's
      denominator. A matching role name alone does not establish equipment
      ownership, units, operation proof or a qualified physical relationship.
    </p>
    <ul>
      <li v-for="line in rule.aircxPresentation.conversion" :key="line">
        {{ line }}
      </li>
    </ul>
    <p>
      <a :href="rule.aircxPresentation.bindingSchema"
        >Inspect the explicit binding schema</a
      >
      ·
      <a :href="rule.aircxPresentation.outputSchema"
        >Inspect the completed-window output schema</a
      >
      ·
      <a :href="rule.aircxPresentation.parameterContract"
        >Inspect parameter units and domains</a
      >
    </p>
  </section>
</template>
