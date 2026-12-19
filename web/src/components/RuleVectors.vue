<script setup lang="ts">
import UtilitySIVectors from "./UtilitySIVectors.vue";
import ChilledWaterVectors from "./ChilledWaterVectors.vue";
import type { Rule } from "../lib/content";
defineProps<{ rule: Rule }>();
function download(value: unknown, filename: string) {
  const url = URL.createObjectURL(
    new Blob([JSON.stringify(value, null, 2)], { type: "application/json" }),
  );
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  anchor.click();
  URL.revokeObjectURL(url);
}
</script>
<template>
  <p v-if="rule.terminalSetbackPresentation">
    Download the original requests, expected results and typed Series data in
    the terminal setback examples section.
  </p>
  <p v-else-if="rule.zoneComfortPresentation">
    Exact typed request, complete19 expected and sidecar JSON downloads appear
    in the canonical zone comfort section. No CSV or browser-evaluated
    substitute is manufactured.
  </p>
  <UtilitySIVectors
    v-else-if="rule.utilitySIPresentation"
    :presentation="rule.utilitySIPresentation"
  />
  <ChilledWaterVectors
    v-else-if="rule.chilledWaterPresentation"
    :presentation="rule.chilledWaterPresentation"
  />
  <template v-else-if="rule.resetTrimVectors"
    ><h2>Literal composite source cases</h2>
    <ul>
      <li v-for="item in rule.resetTrimVectors" :key="item.case.case_id">
        {{ item.case.case_id }} ({{ item.case.kind }}) ·
        <a
          :href="`./vectors/${rule.id}/${item.case.case_id}/case.json`"
          download
          >Original case.json</a
        >
        ·
        <a
          :href="`./vectors/${rule.id}/${item.case.case_id}/case.json#/request`"
          >Request JSON</a
        >
        ·
        <a
          :href="`./vectors/${rule.id}/${item.case.case_id}/case.json#/expected`"
          >Literal expected JSON</a
        >
      </li>
    </ul></template
  >
  <template v-else>
    <h2>
      {{
        rule.economizerVectors ||
        rule.unitaryVectors ||
        rule.aircxVectors ||
        "vpacc" in rule.pipeline
          ? rule.implementations.rust.status !== "not_implemented" &&
            rule.implementations.rust.path
            ? "Hand vectors (native batch available)"
            : "Hand vectors (native unavailable)"
          : "Golden vectors"
      }}
    </h2>
    <ul>
      <li
        v-for="item in rule.economizerVectors ||
        rule.aircxVectors ||
        rule.unitaryVectors ||
        rule.vectors"
        :key="item.case.id"
      >
        {{ item.case.title || item.case.id }} ({{ item.case.kind }})
        <button @click="download(item, `${rule.id}-${item.case.id}.json`)">
          Download vector
        </button>
        <span
          v-for="filename in rule.aircxVectors
            ? ['case.json', 'expected.json']
            : 'typedInput' in item.case
              ? ['input.typed.json', 'input.csv', 'case.json', 'expected.json']
              : ['input.csv', 'case.json', 'expected.json']"
          :key="filename"
        >
          ·
          <a
            :href="`./vectors/${rule.id}/${item.case.id}/${filename}`"
            download
            >{{ filename }}</a
          ></span
        >
      </li>
    </ul>
  </template>
</template>
