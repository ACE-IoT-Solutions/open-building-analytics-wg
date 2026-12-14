<script setup lang="ts">
import { computed, ref, shallowRef, watch } from "vue";
import { loadRule, isCanonicalRule, type Rule } from "../lib/content";
import InteractiveExample from "./InteractiveExample.vue";
const props = defineProps<{ ruleId: string; imperial: boolean }>();
const rule = shallowRef<Rule | null>(null);
const nativeRule = computed(() =>
  rule.value &&
  isCanonicalRule(rule.value) &&
  rule.value.implementations.rust.path &&
  rule.value.implementations.rust.status !== "not_implemented"
    ? rule.value
    : null,
);
const error = ref("");
const opened = ref(false);
watch(
  () => [props.ruleId, opened.value] as const,
  async ([id, open], _, onCleanup) => {
    let active = true;
    onCleanup(() => {
      active = false;
    });
    rule.value = null;
    error.value = "";
    if (!open) return;
    try {
      const loaded = await loadRule(id);
      if (active) rule.value = loaded;
    } catch (failure) {
      if (active) error.value = String(failure);
    }
  },
);
</script>
<template>
  <button v-if="!opened" type="button" @click="opened = true">
    Open live example
  </button>
  <div v-else>
    <p v-if="error" role="alert">{{ error }}</p>
    <template v-else-if="rule">
      <p>
        <a :href="`#rules/${rule.id}`"
          >{{ rule.title }} · full rule and source evidence</a
        >
      </p>
      <InteractiveExample
        v-if="nativeRule"
        :key="nativeRule.id"
        :rule="nativeRule"
        :imperial="imperial"
      />
      <p v-else>
        Interactive evaluation awaits an available native Rust profile.
      </p>
    </template>
    <p v-else role="status">Loading rule example…</p>
  </div>
</template>
