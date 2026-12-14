<script setup lang="ts">
import { computed, onBeforeUnmount, ref, watch } from "vue";
import type { Rule } from "../lib/content";
import { loadCodeAsset } from "../lib/code-assets";
const props = defineProps<{
  rule: Rule;
  language: keyof Rule["implementations"];
}>();
const source = ref("");
const html = ref("");
const loading = ref(false);
const error = ref("");
const copied = ref("");
let generation = 0;
const reference = computed(() => props.rule.codeAssets?.[props.language]);
const repository = computed(() => {
  const path = props.rule.implementations[props.language]?.path;
  return path
    ? `https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/blob/main/${path}`
    : undefined;
});
async function load() {
  const current = ++generation;
  source.value = "";
  html.value = "";
  error.value = "";
  copied.value = "";
  loading.value = false;
  if (props.language !== "cdl") {
    source.value = props.rule.code[props.language] ?? "";
    html.value = props.rule.codeHtml[props.language] ?? "";
    return;
  }
  const asset = reference.value;
  if (!asset || !repository.value) return;
  if (asset.sourcePath !== props.rule.implementations.cdl?.path) {
    error.value = "Implementation source reference does not match this rule.";
    return;
  }
  loading.value = true;
  try {
    const payload = await loadCodeAsset(
      asset,
      new URL(import.meta.env.BASE_URL, document.baseURI),
    );
    if (current !== generation) return;
    source.value = payload.source;
    html.value = payload.previewHtml;
  } catch (failure) {
    if (current === generation) error.value = String(failure);
  } finally {
    if (current === generation) loading.value = false;
  }
}
watch(
  () => [
    props.rule.id,
    props.language,
    props.rule.implementations[props.language]?.path,
    JSON.stringify(reference.value),
  ],
  load,
  { immediate: true },
);
onBeforeUnmount(() => {
  generation++;
});
async function copy() {
  const current = generation;
  const complete = source.value;
  try {
    await navigator.clipboard.writeText(complete);
    if (current === generation) copied.value = "Complete source copied.";
  } catch {
    if (current === generation)
      copied.value =
        "Copy failed. Open the repository file to get the complete source.";
  }
}
</script>
<template>
  <div v-if="repository" class="implementation-source">
    <a :href="repository">Repository file</a>
    <p v-if="loading" role="status">Loading complete CDL source…</p>
    <p v-if="error" role="alert">
      {{ error }} <button @click="load">Retry source</button>
    </p>
    <template v-if="source">
      <p v-if="language === 'cdl' && reference">
        JSON preview: {{ reference.previewLineCount }} of
        {{ reference.lineCount }} lines. Copy code includes the complete source
        ({{ reference.sourceBytes }} bytes).
      </p>
      <button @click="copy">Copy code</button>
      <p v-if="copied" role="status">{{ copied }}</p>
      <!-- Build-generated Shiki HTML; deferred bytes are SHA-256 verified before use. -->
      <!-- eslint-disable vue/no-v-html -->
      <div
        class="table-scroll"
        :class="{ 'bounded-preview': language === 'cdl' }"
        role="region"
        aria-label="Implementation source preview"
        tabindex="0"
        v-html="html"
      />
      <!-- eslint-enable vue/no-v-html -->
    </template>
  </div>
</template>
<style scoped lang="scss">
.bounded-preview {
  max-height: 32rem;
  overflow: auto;
}
.implementation-source {
  margin-block: 0.75rem;
  button {
    margin-inline: 0.5rem;
  }
}
</style>
