<script setup lang="ts">
import type { ScreeningBinding, ScreeningSourceSummary } from "../lib/runtime";
defineProps<{
  profileId: string;
  summary: ScreeningSourceSummary | null;
  binding?: ScreeningBinding;
}>();
</script>
<template>
  <section aria-label="Source screening summary and qualified binding">
    <h3>Original SQL screening summary</h3>
    <p>
      Exact decimal strings preserve the source result. Missing measurements can
      produce a false CASE result; this is not proof of healthy equipment. This
      profile has no five-percent running-sample floor.
    </p>
    <p>
      <code>{{ profileId }}</code>
    </p>
    <p v-if="summary === null">
      The empty SQL group has no source summary (null).
    </p>
    <div
      v-else
      class="table-scroll"
      role="region"
      aria-label="Exact source summary"
      tabindex="0"
    >
      <table>
        <thead>
          <tr>
            <th scope="col">Source member</th>
            <th scope="col">Exact value</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(value, name) in summary" :key="name">
            <th scope="row">{{ name }}</th>
            <td>{{ value === null ? "null" : value }}</td>
          </tr>
        </tbody>
      </table>
    </div>
    <details v-if="binding">
      <summary>Explicit qualified binding</summary>
      <pre>{{ JSON.stringify(binding, null, 2) }}</pre>
    </details>
  </section>
</template>
<style scoped lang="scss">
.table-scroll {
  overflow-x: auto;
  max-width: 100%;
}
table {
  border-collapse: collapse;
  min-width: 28rem;
}
th,
td {
  padding: 0.5rem;
  text-align: left;
  white-space: nowrap;
}
pre {
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}
code {
  overflow-wrap: anywhere;
}
</style>
