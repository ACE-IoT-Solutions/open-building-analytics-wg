<script setup lang="ts">
import type { Rule } from "../lib/content";
defineProps<{ rule: Rule }>();
</script>
<template>
  <section aria-label="Draft source SQL screening contract">
    <h3>Draft SQL screening profile</h3>
    <p>
      This page records an attributed Open-FDD SQL screen. Independent review covers
      the original 163 cases and 20 additional controls; no native evaluator is
      available.
      Required columns and explicit own-AHU or resolved model-proof provenance
      must be bound; missing points and feeder relationships are never inferred.
    </p>
    <p>
      These are current-row comparisons. Only SAT deviation uses a startup row
      bank. Missing comparisons can become SQL CASE false while held time
      remains covered. False is not proof of healthy equipment. There is no
      five-percent running-sample floor or canonical sensor-coverage gate.
    </p>
    <ul>
      <li v-for="role in rule.roles.required" :key="role.name">
        Required: {{ role.name }} ({{ role.unit }})
      </li>
      <li v-for="role in rule.roles.optional" :key="role.name">
        Optional typed-NULL binding: {{ role.name }} ({{ role.unit }})
      </li>
    </ul>
  </section>
</template>
