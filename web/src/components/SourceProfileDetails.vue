<script setup lang="ts">
import type { Rule, SourceProfilePresentation } from "../lib/generated/cards";
defineProps<{
  rule: Rule;
  profile: SourceProfilePresentation;
  highlighted: string;
}>();
</script>
<template>
  <section
    class="source-profile"
    aria-label="Source-profile definition and limits"
  >
    <h3>Explicit source profile</h3>
    <p>
      <code>{{ profile.id }}</code> · {{ profile.sourceRuleId }}
    </p>
    <p>
      These definitions retain the pinned source's row, numeric and summary
      behavior. The canonical G36 interpretations remain separate. Declared
      inputs are in SI; the source-wire adapter and original parameter metadata
      are recorded below.
    </p>
    <p v-if="rule.implementations.rust.status === 'not_implemented'">
      <strong
        >Native Rust evaluation of this source profile is not
        implemented.</strong
      >
    </p>
    <p>
      Definitions, source bindings and independent vectors can be inspected and
      downloaded. Availability comes from the implementation cells; this page
      does not run a substitute browser formula.
    </p>
    <ul>
      <li>Clock: {{ profile.clock }}</li>
      <li>Streaming admitted: {{ profile.streaming ? "yes" : "no" }}</li>
      <li>
        Original source commit: <code>{{ profile.sourceCommit }}</code>
      </li>
      <li>
        SQL witness: <code>{{ profile.sqlFile }}</code>
      </li>
      <li>
        SQL SHA256: <code>{{ profile.sqlSha256 }}</code>
      </li>
    </ul>
    <h3>Declared column bindings</h3>
    <p>
      Column identity alone does not qualify equipment scope, sensing placement,
      units or proof evidence. These source columns do not assert exact physical
      ports or automatic MAT/SAT station substitutions. Required means column
      shape; it does not add a nonnull validity gate. The operand metadata
      records the selected source's missing-value behavior.
    </p>
    <ul>
      <li v-for="role in rule.roles.required" :key="role.name">
        <strong>Required:</strong> <code>{{ role.name }}</code> ·
        {{ role.unit }} · {{ role.quantityKind }}
      </li>
      <li v-for="role in rule.roles.optional" :key="role.name">
        <strong>Optional:</strong> <code>{{ role.name }}</code> ·
        {{ role.unit }} · {{ role.quantityKind }}
      </li>
    </ul>
    <h3>Source-wire operand references</h3>
    <p>
      Symbols and expression nodes refer to these explicit metadata bindings.
      The details preserve source column, missing-value, adapter and SQL
      type-route descriptions.
    </p>
    <p id="source-wire-instructions">
      Scroll this table horizontally on small screens, or focus it and use arrow
      keys. Open an operand's binding details to inspect its source policy.
    </p>
    <div
      class="source-table"
      role="region"
      aria-label="Source-wire operand table"
      aria-describedby="source-wire-instructions"
      tabindex="0"
    >
      <table>
        <thead>
          <tr>
            <th>Operand</th>
            <th>Kind / source unit</th>
            <th>Binding metadata</th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="operand in profile.operands"
            :key="operand.id"
            :class="{ 'point-highlighted': highlighted === operand.id }"
          >
            <th scope="row">
              <code>{{ operand.id }}</code>
            </th>
            <td>{{ operand.kind }} · {{ operand.unit }}</td>
            <td>
              <details>
                <summary>Binding details</summary>
                <pre>{{ operand.details }}</pre>
              </details>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <details>
      <summary>Original parameter keys, registry defaults and bounds</summary>
      <p>
        Public overrides are finite numeric binary64 values, not decimal strings
        or booleans. The text below quotes source-registry defaults rather than
        a live conversion or rendered SQL token. The native codec converts SI to
        the wire once, then the original renderer chooses integer-if-whole or
        shortest-round-trip literal text and its SQL type route.
      </p>
      <div
        class="source-table"
        role="region"
        aria-label="Source parameter metadata table"
        tabindex="0"
      >
        <table>
          <thead>
            <tr>
              <th>Canonical parameter / SI unit</th>
              <th>Source key / original registry default</th>
              <th>Adapter and recorded metadata</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="parameter in profile.parameters" :key="parameter.name">
              <th scope="row">
                {{ parameter.name }} · {{ parameter.canonicalUnit }}
              </th>
              <td>
                <code>{{ parameter.wireKey }}</code><br /><code>{{
                  parameter.sourceDefaultLiteral
                }}</code>
                {{ parameter.sourceUnit }}
              </td>
              <td>
                {{ parameter.adapter }}
                <details>
                  <summary>Parameter details</summary>
                  <pre>{{ parameter.details }}</pre>
                </details>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </details>
    <details>
      <summary>
        Original declarations, binding precedence and internal constants
      </summary>
      <pre>{{ profile.bindingDetails }}</pre>
    </details>
    <details>
      <summary>Numeric, clock and summary contract metadata</summary>
      <pre>{{ profile.policyDetails }}</pre>
    </details>
  </section>
</template>
<style scoped lang="scss">
.source-profile {
  overflow-wrap: anywhere;
}
.source-table {
  max-width: 100%;
  overflow: auto;
  margin-block: 1rem;
}
.source-table:focus-visible {
  outline: 3px solid var(--oba-brand-cyan);
  outline-offset: 2px;
}
table {
  min-width: 60rem;
}
th,
td {
  vertical-align: top;
}
pre {
  white-space: pre-wrap;
  overflow-wrap: anywhere;
  font-size: 0.875rem;
}
</style>
