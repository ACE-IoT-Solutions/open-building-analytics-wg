<script setup lang="ts">
import type { Rule } from "../lib/content";
type Language = keyof Rule["implementations"];
defineProps<{ modelValue: Language }>();
const emit = defineEmits<{ "update:modelValue": [value: Language] }>();
const languages: Language[] = ["python", "rust", "sql", "r", "axon", "cdl"];
function navigate(event: KeyboardEvent, index: number) {
  let next: number;
  if (event.key === "ArrowRight") next = (index + 1) % languages.length;
  else if (event.key === "ArrowLeft")
    next = (index + languages.length - 1) % languages.length;
  else if (event.key === "Home") next = 0;
  else if (event.key === "End") next = languages.length - 1;
  else return;
  event.preventDefault();
  emit("update:modelValue", languages[next]);
  (event.currentTarget as HTMLElement).parentElement
    ?.querySelectorAll<HTMLButtonElement>('[role="tab"]')
    [next].focus();
}
</script>
<template>
  <div
    role="tablist"
    aria-label="Implementation language"
    class="language-tabs"
  >
    <button
      v-for="(name, index) in languages"
      :id="`code-${name}`"
      :key="name"
      role="tab"
      :aria-selected="name === modelValue"
      aria-controls="code-panel"
      :tabindex="name === modelValue ? 0 : -1"
      @click="emit('update:modelValue', name)"
      @keydown="navigate($event, index)"
    >
      {{ name }}
    </button>
  </div>
</template>
<style scoped lang="scss">
.language-tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}
[aria-selected="true"] {
  border: 2px solid var(--oba-brand-orange);
  font-weight: 700;
}
</style>
