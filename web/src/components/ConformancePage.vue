<script setup lang="ts">
import matrix from "../../public/conformance.json";
import AggregateProfileEvidence from "./AggregateProfileEvidence.vue";
import UtilityAggregateEvidence from "./UtilityAggregateEvidence.vue";
import ZoneProfileEvidence from "./ZoneProfileEvidence.vue";

const statusCounts: Record<string, number> = {};
for (const rule of matrix.rules) {
  for (const cell of Object.values(rule.languages)) {
    statusCounts[cell.status] = (statusCounts[cell.status] || 0) + 1;
  }
}

function hasCurrentCaseResults(status: string) {
  return status === "verified" || status === "failing";
}
</script>
<template>
  <section>
    <h1>Conformance evidence</h1>
    <p>
      A verified cell records a comparison of the native implementation with
      every independent golden vector for the stated draft semantics. Source
      review remains separate.
    </p>
    <p>
      Global contracts verified: {{ statusCounts.verified || 0 }} · Stale
      evidence: {{ statusCounts.stale || 0 }} · Awaiting a report:
      {{ statusCounts.unverified || 0 }} · Failing current verification:
      {{ statusCounts.failing || 0 }}
    </p>
    <p>
      “Stale” means the saved report belongs to an earlier source or corpus
      revision. “Unverified” means an implementation has no report. Both still
      block conformance; neither indicates a current numerical test failed.
      “Failing” means the available evidence fails comparison or validation.
    </p>
    <p>
      CDL/CXF entries marked “not applicable” are outside the current support
      scope. They are excluded from required case counts and are not unfinished
      implementations or failed tests. Existing supported CDL rules remain in
      scope.
    </p>
    <p>
      Spec {{ matrix.specVersion }} · <code>{{ matrix.corpusDigest }}</code>
    </p>
    <p>
      Recorded evidence build
      <code>{{ matrix.buildCommit || "unavailable" }}</code><span
        v-if="matrix.worktreeDirty"
      >
        (includes local changes)</span
      >.
    </p>
    <p>
      Open-FDD reference:
      <a
        :href="`${matrix.upstream.repository.replace(/\.git$/, '')}/tree/${matrix.upstream.commit}`"
        >{{ matrix.upstream.release }} · {{ matrix.upstream.commit }}</a
      >
    </p>
    <div class="table-scroll">
      <table>
        <caption>
          Rule by language; inspect a status for the evidence or missing work.
        </caption>
        <thead>
          <tr>
            <th scope="col">Rule</th>
            <th scope="col">Review</th>
            <th
              v-for="language in matrix.languages"
              :key="language"
              scope="col"
            >
              {{ language === "cdl" ? "CDL/CXF" : language }}
            </th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="rule in matrix.rules" :key="rule.id">
            <th scope="row">
              <a :href="`#rules/${rule.id}`">{{ rule.id }}</a>
              <p>Revision {{ rule.revision }}</p>
            </th>
            <td>{{ rule.status }}</td>
            <td v-for="language in matrix.languages" :key="language">
              <details>
                <summary>
                  {{
                    rule.languages[language as keyof typeof rule.languages]
                      .status
                  }}
                </summary>
                <p>
                  {{
                    rule.languages[language as keyof typeof rule.languages]
                      .reason
                  }}
                </p>
                <p
                  v-if="
                    hasCurrentCaseResults(
                      rule.languages[language as keyof typeof rule.languages]
                        .status,
                    )
                  "
                >
                  {{
                    rule.languages[language as keyof typeof rule.languages]
                      .casesPassed
                  }}
                  /
                  {{
                    rule.languages[language as keyof typeof rule.languages]
                      .casesRequired
                  }}
                  cases
                </p>
                <p
                  v-else-if="
                    ['stale', 'unverified'].includes(
                      rule.languages[language as keyof typeof rule.languages]
                        .status,
                    )
                  "
                >
                  Current case coverage is unverified ({{
                    rule.languages[language as keyof typeof rule.languages]
                      .casesRequired
                  }}
                  required).
                </p>
              </details>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <p>
      <a href="./conformance.json" download
        >Download the machine-readable matrix</a
      >
    </p>
    <AggregateProfileEvidence :rules="matrix.rules" />
    <UtilityAggregateEvidence :rules="matrix.rules" />
    <ZoneProfileEvidence :rules="matrix.rules" />
  </section>
</template>
