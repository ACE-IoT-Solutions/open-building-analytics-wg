<script setup lang="ts">
import LogicDiagram from "./LogicDiagram.vue";
withDefaults(
  defineProps<{
    graph: {
      nodes: { id: string; label: string }[];
      edges: { from: string; to: string }[];
    };
    mathHtml: string;
    policy?: "canonical" | "apar";
  }>(),
  { policy: "canonical" },
);
</script>
<template>
  <section aria-labelledby="eligibility-title">
    <h3 id="eligibility-title">Input eligibility</h3>
    <p v-if="policy === 'apar'">
      False or unknown eligibility is unassessed. The affected rule streak
      resets; valid role-local measurement banks and occupied/mode clocks
      continue. No missing current operand is replaced by a past bank value.
    </p>
    <p v-else>
      False or unknown eligibility means unassessed, rather than healthy.
      Confirmation resets; measurement windows, fan activation and active time
      remain intact. Commissioning test mode cannot bypass this condition.
    </p>
    <!-- Build-time KaTeX, with trust:false. -->
    <!-- eslint-disable-next-line vue/no-v-html -->
    <div class="table-scroll" v-html="mathHtml" />
    <LogicDiagram :graph="graph" purpose="eligibility" />
  </section>
</template>
