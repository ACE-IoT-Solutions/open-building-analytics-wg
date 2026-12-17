<script setup lang="ts">
import { computed, ref, watch } from "vue";
import type { Rule } from "../lib/content";
const props = defineProps<{ rule: Rule }>();
const selected = ref(0);
watch(
  () => props.rule.id,
  () => {
    selected.value = 0;
  },
);
const example = computed(
  () => props.rule.condenserWaterPresentation?.examples[selected.value],
);
</script>
<template>
  <section aria-label="Read-only condenser-water hand examples">
    <h3>Read an independent hand example</h3>
    <p>
      These seven cases preserve original requests and independently authored
      expected results. Selecting or downloading a case does not evaluate it.
      Browser evaluation is unavailable for this source profile.
    </p>
    <p>
      The named Python and Rust profile uses source-screening booleans. It does
      not establish canonical fault, healthy or unknown states or commissioned
      controls. Its implementation and evidence tables record qualification
      separately.
    </p>
    <label>
      Hand example
      <select v-model="selected">
        <option
          v-for="(item, index) in rule.condenserWaterPresentation?.examples"
          :key="item.id"
          :value="index"
        >
          {{ item.kind }} · {{ item.id }}
        </option>
      </select>
    </label>
    <ul v-if="example">
      <li v-for="file in example.files" :key="file.name">
        <a :href="file.url" download>Download {{ file.name }}</a>
        <details>
          <summary>File SHA-256</summary>
          <code>{{ file.sha256 }}</code>
        </details>
      </li>
    </ul>
  </section>
</template>
