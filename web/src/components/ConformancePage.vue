<script setup lang="ts">
import matrix from "../../public/conformance.json";
import AggregateProfileEvidence from "./AggregateProfileEvidence.vue";
import UtilityAggregateEvidence from "./UtilityAggregateEvidence.vue";
import ZoneProfileEvidence from "./ZoneProfileEvidence.vue";
</script>
<template>
  <section>
    <h1>Conformance evidence</h1>
    <p>
      Each cell compares the native implementation with every independent golden
      vector. This verifies the stated draft semantics; source review remains
      separate.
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
      Build <code>{{ matrix.buildCommit || "unavailable" }}</code><span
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
                    rule.languages[language as keyof typeof rule.languages]
                      .status !== 'not applicable'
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
