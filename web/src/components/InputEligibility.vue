<script setup lang="ts">
import LogicDiagram from "./LogicDiagram.vue";
defineProps<{
  graph: {
    nodes: { id: string; label: string }[];
    edges: { from: string; to: string }[];
  };
  mathHtml: string;
}>();
</script>
<template>
  <section aria-labelledby="eligibility-title">
    <h3 id="eligibility-title">Input eligibility</h3>
    <p>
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
