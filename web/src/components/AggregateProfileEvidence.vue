<script setup lang="ts">
import { computed, useId } from "vue";
import {
  aggregateEvidence,
  oaOutputId,
  oaProfileId,
  profileLanguages,
  profileReportHref,
} from "../lib/aggregateProfileEvidence";
const props = defineProps<{ rules: readonly unknown[] }>();
const evidence = computed(() => aggregateEvidence(props.rules));
const titleId = `aggregate-profile-${useId()}`;
const labels = {
  python: "Python",
  rust: "Rust",
  sql: "SQL",
  r: "R",
  axon: "Axon",
  cdl: "CDL",
};
</script>
<template>
  <section aria-label="OA aggregate profile evidence">
    <h2 :id="titleId">OA aggregate profile — Level 1</h2>
    <p>
      These cells cover complete aggregate and declared refusal envelopes: exact
      decimal text, nulls and source errors across 101 cases. The global rule
      table records its own contract separately. Source review and commissioning
      remain separate from vector conformance.
    </p>
    <dl>
      <dt>Profile</dt>
      <dd>
        <code>{{ oaProfileId }}</code>
      </dd>
      <dt>Output contract</dt>
      <dd>
        <code>{{ oaOutputId }}</code>
      </dd>
      <template v-if="evidence"
        ><dt>Authority</dt>
        <dd>
          <code>{{ evidence.authorityId }}</code>
        </dd></template
      >
    </dl>
    <p v-if="!evidence">
      Current aggregate profile evidence is unavailable in this matrix.
    </p>
    <div
      class="table-scroll"
      role="region"
      :aria-labelledby="titleId"
      tabindex="0"
    >
      <table>
        <caption>
          Aggregate profile only; all six target languages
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
          <tr
            v-for="language in profileLanguages"
            :key="language"
            :data-profile-language="language"
          >
            <th scope="row">{{ labels[language] }}</th>
            <td>
              {{
                evidence?.languages[language].status || "Evidence unavailable"
              }}
            </td>
            <td class="counts">
              <template
                v-if="
                  evidence &&
                  ['stale', 'unverified'].includes(
                    evidence.languages[language].status,
                  )
                "
              >
                Awaiting current verification (101 required)
              </template>
              <template
                v-else-if="evidence?.languages[language].casesRequired === 101"
                >{{ evidence.languages[language].casesPassed }} / 101</template
              >
              <template v-else>Membership unavailable</template>
            </td>
            <td>
              <p>
                {{
                  evidence?.languages[language].reason ||
                  "No current aggregate profile record is included."
                }}
              </p>
              <template
                v-for="name in evidence?.languages[language].reports || []"
                :key="name"
              >
                <p v-if="profileReportHref(name)">
                  <a :href="profileReportHref(name)!" download
                    >Download {{ labels[language] }} profile report</a
                  >
                </p>
              </template>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <p>
      <a
        href="./spec/evaluation-profiles/_generated/oa1-aggregate-v1.json"
        download
        >Download the membership manifest</a
      >
      ·
      <a href="./spec/minimum-oa/v1/response.schema.json" download
        >Output schema</a
      >
      · <a href="./conformance.json" download>Complete matrix</a>
    </p>
    <p>
      Educational screening references require commissioning and field
      validation for operational use.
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
