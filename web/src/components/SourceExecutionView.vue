<script setup lang="ts">
import type {
  SourceExecution,
  SourceSummary,
  ScreeningSourceSummary,
} from "../lib/runtime";
defineProps<{
  profileId: string;
  execution: SourceExecution;
  summary: SourceSummary | ScreeningSourceSummary | null;
  sample: number;
}>();
</script>
<template>
  <section class="source-execution" aria-label="Actual native Source execution">
    <h3>Actual native Source execution</h3>
    <p>
      <code>{{ profileId }}</code> · {{ execution.version }}
    </p>
    <p>
      Original UTC microsecond coordinate:
      <code>{{
        execution.clockMicroseconds[sample] ?? "no observation"
      }}</code>. No hidden control-event rows are added.
    </p>
    <div
      class="table-scroll"
      role="region"
      aria-label="Exact native Source summary"
      tabindex="0"
    >
      <table>
        <caption>
          Exact source summary strings; nulls and decimal scale are retained
        </caption>
        <thead>
          <tr>
            <th>Field</th>
            <th>Native source value</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(value, key) in summary" :key="key">
            <th scope="row">{{ key }}</th>
            <td>
              <code>{{ value === null ? "null" : value }}</code>
            </td>
          </tr>
        </tbody>
      </table>
      <p v-if="summary === null">
        Source summary: null (no source aggregate row).
      </p>
    </div>
    <details>
      <summary>Actual effective wire parameters and literal text</summary>
      <div
        class="table-scroll"
        role="region"
        aria-label="Actual wire parameter literals"
        tabindex="0"
      >
        <table>
          <thead>
            <tr>
              <th>Wire key</th>
              <th>Value</th>
              <th>Literal text</th>
              <th>Kind</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(parameter, key) in execution.wireParameters" :key="key">
              <th>{{ key }}</th>
              <td>{{ parameter.value }}</td>
              <td>
                <code>{{ parameter.literalText }}</code>
              </td>
              <td>{{ parameter.literalKind }}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <p>
        Explicit canonical keys:
        {{ execution.explicitCanonicalOverrideKeys.join(", ") || "none" }}.
        Explicit wire keys:
        {{ execution.explicitWireOverrideKeys.join(", ") || "none" }}.
      </p>
    </details>
    <details>
      <summary>Actual source operand provenance at this row</summary>
      <ul>
        <li v-for="(origins, key) in execution.operandProvenance" :key="key">
          <code>{{ key }}</code>: {{ origins[sample] ?? "not available" }}
        </li>
      </ul>
      <p>
        Source fallback values are not measured zeros. Capture availability
        belongs to the declared native engine policy.
      </p>
    </details>
    <details>
      <summary>Native suppression and exact held totals</summary>
      <pre>{{
        JSON.stringify(
          {
            suppression: execution.suppression,
            heldTotalsMicroseconds: execution.heldTotalsMicroseconds,
            fixedSourceLiterals: execution.fixedSourceLiterals,
          },
          null,
          2,
        )
      }}</pre>
    </details>
  </section>
</template>
<style scoped lang="scss">
.source-execution {
  overflow-wrap: anywhere;
}
pre {
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}
</style>
