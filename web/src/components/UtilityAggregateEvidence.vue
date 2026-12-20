<script setup lang="ts">
import { computed, useId } from "vue";
import {
  profileLanguages,
  profileReportHref,
} from "../lib/aggregateProfileEvidence";
import {
  utilityAggregateEvidence,
  utilityOutputId,
  utilityProfileId,
} from "../lib/utilityAggregateEvidence";

const props = defineProps<{ rules: readonly unknown[] }>();
const evidence = computed(() => utilityAggregateEvidence(props.rules));
const titleId = `utility-aggregate-${useId()}`;
</script>

<template>
  <section aria-label="Utility SI aggregate profile evidence">
    <h2>Utility SI aggregate profile — Level 1</h2>
    <p>
      Interval and monthly utility rules each have seven independently authored
      cases. These cells cover whole aggregate results and typed SQL output. The
      Python API transports PostgreSQL evaluation; native Python arithmetic
      remains unavailable. Global language evidence is recorded separately.
    </p>
    <p>
      The fixed 720 marker is a source proxy, not measured fault time. These
      results have no sample alarm series, measured coverage or severity. Review
      utility relations, equipment scope, units and temporal bindings before
      use.
    </p>
    <dl>
      <dt>Profile</dt>
      <dd>
        <code>{{ utilityProfileId }}</code>
      </dd>
      <dt>Output contract</dt>
      <dd>
        <code>{{ utilityOutputId }}</code>
      </dd>
    </dl>
    <p v-if="!evidence">
      Current utility aggregate profile evidence is unavailable in this matrix.
    </p>
    <div v-for="rule in evidence || []" :key="rule.ruleId">
      <h3 :id="`${titleId}-${rule.ruleId}`">
        <a :href="`#rules/${rule.ruleId}`">{{ rule.ruleId }}</a>
      </h3>
      <div
        class="table-scroll"
        role="region"
        :aria-labelledby="`${titleId}-${rule.ruleId}`"
        tabindex="0"
      >
        <table>
          <caption>
            Named utility aggregate profile; all six target languages
          </caption>
          <thead>
            <tr>
              <th scope="col">Language</th>
              <th scope="col">Level 1 status</th>
              <th scope="col">Cases</th>
              <th scope="col">Evidence and reason</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="language in profileLanguages" :key="language">
              <th scope="row">{{ language }}</th>
              <td>{{ rule.languages[language].status }}</td>
              <td class="counts">
                <template
                  v-if="
                    ['stale', 'unverified'].includes(
                      rule.languages[language].status,
                    )
                  "
                >
                  Awaiting current verification (7 required)
                </template>
                <template v-else
                  >{{ rule.languages[language].casesPassed }} / 7</template
                >
              </td>
              <td>
                <p>{{ rule.languages[language].reason }}</p>
                <template
                  v-for="name in rule.languages[language].reports"
                  :key="name"
                >
                  <p v-if="profileReportHref(name)">
                    <a :href="profileReportHref(name)!" download
                      >Download {{ language }} profile report</a
                    >
                  </p>
                </template>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
    <p>
      <a
        href="./spec/evaluation-profiles/_generated/utility-si-v1.json"
        download
        >Membership manifest</a
      >
      ·
      <a href="./spec/utility-si/v1/response.schema.json" download
        >Output schema</a
      >
      · <a href="./conformance.json" download>Complete matrix</a>
    </p>
    <p>
      Educational screening references require commissioning and field
      validation.
    </p>
  </section>
</template>

<style scoped lang="scss">
table {
  min-width: 42rem;
}
.table-scroll:focus-visible {
  outline: 3px solid var(--oba-brand-cyan);
  outline-offset: 2px;
}
td {
  vertical-align: top;
}
.counts {
  white-space: nowrap;
}
dd {
  margin-inline-start: 0;
  margin-block-end: 0.75rem;
}
dd code {
  white-space: normal;
  overflow-wrap: anywhere;
}
</style>
