<script setup lang="ts">
import { computed, ref, watch } from "vue";
import type { Rule } from "../lib/content";
import { exactJson } from "../lib/aircx/transport";
const props = defineProps<{ rule: Rule }>();
const selected = ref(0);
watch(
  () => props.rule.id,
  () => {
    selected.value = 0;
  },
);
const example = computed(() => props.rule.aircxVectors?.[selected.value]);
const envelope = computed(() => {
  const expected = example.value?.expected;
  if (!expected) return undefined;
  if ("encoding" in expected) return expected.envelope;
  return "completedRecords" in expected ? expected : undefined;
});
const observations = computed(() => {
  const expected = example.value?.expected;
  if (!expected) return undefined;
  return "encoding" in expected
    ? expected.observationBlocks
    : "observationEligibility" in expected
      ? expected.observationEligibility
      : undefined;
});
const format = (value: unknown) =>
  value === undefined ? "" : exactJson(value, 2);
</script>
<template>
  <section v-if="example" aria-label="Read-only completed-window hand example">
    <h3>Read a literal hand example</h3>
    <p>
      These are independently reviewed, pre-native hand outcomes. Selection
      reads stored evidence only. It does not run a detector, edit a threshold
      or infer a healthy result from an incomplete window.
    </p>
    <label>
      Hand example
      <select v-model="selected">
        <option
          v-for="(item, index) in rule.aircxVectors"
          :key="item.case.id"
          :value="index"
        >
          {{ item.case.title }} ({{ item.case.kind }})
        </option>
      </select>
    </label>
    <p v-if="example.inputCorrection">
      This case uses a separately reviewed input-only correction. Expected
      result bytes are unchanged; the original supplied case remains archived.
      Correction manifest SHA256:
      <code>{{ example.inputCorrection.inputCorrectionManifestSha256 }}</code>.
    </p>
    <p v-if="!example.editorialAnnotation">
      {{ example.case.basis.derivation }}
    </p>
    <template v-if="example.editorialAnnotation">
      <p>
        Reviewed explanatory annotation; the original case download retains its
        historical prose.
      </p>
      <p>{{ example.editorialAnnotation.annotatedDerivation }}</p>
    </template>
    <p>
      Input values use declared canonical SI units. Stored metrics name their
      source-wire units and exact binary64 wireHex. UTC microseconds are decimal
      strings; a repeated block declares literal observations, not
      interpolation.
    </p>
    <details>
      <summary>Qualified binding and parameter overrides</summary>
      <pre tabindex="0" role="region" aria-label="Binding and parameter JSON">{{
        format({
          binding: example.case.binding,
          parameters: example.case.parameters,
        })
      }}</pre>
    </details>
    <details>
      <summary>Original input rows or repeated blocks</summary>
      <pre tabindex="0" role="region" aria-label="Original input JSON">{{
        format(example.case.input)
      }}</pre>
    </details>
    <details open>
      <summary>Completed records and independent companions</summary>
      <pre tabindex="0" role="region" aria-label="Completed record JSON">{{
        format(envelope?.completedRecords)
      }}</pre>
    </details>
    <details>
      <summary>
        Observation eligibility, sensor qualification, pending and aborted banks
      </summary>
      <pre
        tabindex="0"
        role="region"
        aria-label="Eligibility and pending JSON"
        >{{
          format({
            observationEligibility: observations,
            pendingState: envelope?.pendingState,
            abortedBanks: envelope?.abortedBanks,
          })
        }}</pre>
    </details>
    <p>
      <a :href="`./vectors/${rule.id}/${example.case.id}/case.json`" download
        >Download case and embedded input</a
      >
      ·
      <a
        :href="`./vectors/${rule.id}/${example.case.id}/expected.json`"
        download
        >Download literal expected result</a
      >
    </p>
  </section>
</template>
