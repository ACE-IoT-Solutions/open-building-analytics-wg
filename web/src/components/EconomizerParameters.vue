<script setup lang="ts">
import { computed } from "vue";
import type { Rule } from "../lib/content";
const props = defineProps<{ rule: Rule; params: string; disabled: boolean }>();
const emit = defineEmits<{ edit: [name: string, text: string] }>();
const overrides = computed<Record<string, unknown>>(() => {
  try {
    const parsed = JSON.parse(props.params);
    return parsed && typeof parsed === "object" && !Array.isArray(parsed)
      ? parsed
      : {};
  } catch {
    return {};
  }
});
function value(name: string, fallback: number | null) {
  const raw = Object.hasOwn(overrides.value, name)
    ? overrides.value[name]
    : name === "require_run_proof" &&
        Object.hasOwn(overrides.value, "require_operational_gate")
      ? overrides.value.require_operational_gate
      : fallback;
  return typeof raw === "number" && Number.isFinite(raw)
    ? Object.is(raw, -0)
      ? "-0.0"
      : String(raw)
    : "";
}
</script>
<template>
  <fieldset :disabled="disabled" class="economizer-parameters">
    <legend>Canonical parameter controls</legend>
    <p>
      Continuous finite overrides in each stated unit. An absent override
      displays its card default; the native worker validates bounds and resolves
      parameters. Every edit invalidates the prior result and reevaluates the
      complete loaded history. Rapid edits are coalesced; no result cache is
      used.
    </p>
    <label v-for="parameter in rule.parameters" :key="parameter.name">
      {{ parameter.label }} ({{ parameter.unit }})
      <input
        :id="`econ-parameter-${parameter.name}`"
        :name="parameter.name"
        type="number"
        step="any"
        :min="parameter.min ?? undefined"
        :max="parameter.max ?? undefined"
        :value="value(parameter.name, parameter.default)"
        @input="
          emit(
            'edit',
            parameter.name,
            ($event.target as HTMLInputElement).value,
          )
        "
      />
      <small
        >{{ parameter.description }} Bounds: {{ parameter.min }} to
        {{ parameter.max }}.</small
      >
    </label>
  </fieldset>
</template>
<style scoped lang="scss">
fieldset {
  min-width: 0;
}
label {
  display: grid;
  gap: 0.3rem;
  margin-block: 0.7rem;
}
input {
  min-width: 0;
  max-width: 100%;
  width: 100%;
  box-sizing: border-box;
}
</style>
