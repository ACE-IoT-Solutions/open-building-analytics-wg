<script setup lang="ts">
import { computed, useId } from "vue";
import { profileReportHref } from "../lib/aggregateProfileEvidence";
import { zoneProfileEvidence, zoneProfileId } from "../lib/zoneProfileEvidence";
const props = defineProps<{ rules: readonly unknown[] }>();
const evidence = computed(() => zoneProfileEvidence(props.rules));
const titleId = `zone-profile-${useId()}`;
</script>
<template>
  <section aria-label="Zone comfort named Python evidence">
    <h2 :id="titleId">Zone comfort — named Python evidence, Level 2</h2>
    <p>
      These 27 independent cases compare complete result objects and typed
      series with the captured installed Python implementation. Source review
      and site commissioning require separate evidence. The global rule table
      records its own contract.
    </p>
    <p>
      Profile: <code>{{ zoneProfileId }}</code>
    </p>
    <p v-if="!evidence">
      Current Zone profile evidence is unavailable in this matrix.
    </p>
    <div
      v-else
      class="table-scroll"
      role="region"
      :aria-labelledby="titleId"
      tabindex="0"
    >
      <table>
        <caption>
          Named Python profile; 27 independently derived cases
        </caption>
        <thead>
          <tr>
            <th scope="col">Rule</th>
            <th scope="col">Status</th>
            <th scope="col">Cases</th>
            <th scope="col">Evidence</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="row in evidence" :key="row.ruleId">
            <th scope="row">
              <a :href="`#rules/${row.ruleId}`">{{ row.ruleId }}</a>
            </th>
            <td>{{ row.status }}</td>
            <td v-if="['stale', 'unverified'].includes(row.status)">
              Awaiting current verification ({{ row.casesRequired }} required)
            </td>
            <td v-else>{{ row.casesPassed }} / {{ row.casesRequired }}</td>
            <td>
              <p>{{ row.reason }}</p>
              <p v-for="name in row.reports" :key="name">
                <a :href="profileReportHref(name)!" download
                  >Download Python profile report</a
                >
              </p>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <p>
      Educational reference screening logic; commission and verify site controls
      separately.
    </p>
  </section>
</template>
