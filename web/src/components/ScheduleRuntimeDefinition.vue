<script setup lang="ts">
import { computed, ref } from "vue";
import type { Rule } from "../lib/content";
import LogicDiagram from "./LogicDiagram.vue";
const props = defineProps<{ rule: Rule }>();
const selected = ref(0);
const vector = computed(
  () => props.rule.scheduleRuntimePresentation?.vectors[selected.value],
);
</script>
<template>
  <section aria-label="Schedule runtime source context">
    <p>
      Original OBA teaching diagrams of the pinned source profile. Canonical
      role units are SI; literal source wire values retain their declared
      original units.
    </p>
    <h4>Canonical SI physical role declarations</h4>
    <ul>
      <li
        v-for="role in [...rule.roles.required, ...rule.roles.optional]"
        :key="role.name"
      >
        {{ role.name }}: {{ role.unit }} ({{ role.quantityKind }})
      </li>
    </ul>
    <figure
      v-for="figure in rule.scheduleRuntimePresentation?.figures"
      :key="figure.id"
    >
      <figcaption>
        {{ figure.title }} · original OBA teaching diagram
      </figcaption>
      <LogicDiagram
        :graph="figure.graph"
        :viewer-id="`${rule.id}-${figure.id}`"
        :viewer-label="`${rule.title}: ${figure.title}`"
      />
      <p v-if="figure.id === 'timing'">
        Timeline spacing follows authored order, not elapsed time.
      </p>
      <a :href="`vectors/${rule.id}/figures/${figure.id}.mmd`" download
        >Download original diagram source</a
      >
      <details>
        <summary>Authored Mermaid source</summary>
        <pre>{{ figure.source }}</pre>
      </details>
    </figure>
    <details>
      <summary>Literal source requests and independent authority</summary>
      <label
        >Literal source case
        <select v-model="selected">
          <option
            v-for="(item, index) in rule.scheduleRuntimePresentation?.vectors"
            :key="item.id"
            :value="index"
          >
            {{ item.id }}
          </option>
        </select>
      </label>
      <article v-if="vector">
        <h4>{{ vector.id }}</h4>
        <a :href="vector.url" download>Original request JSON</a>
        <a :href="vector.url.replace('request.json', 'expected.json')" download
          >Independent hand expectation</a
        >
        <a :href="vector.url.replace('request.json', 'authority.json')" download
          >Authority record</a
        >
        <pre>{{ JSON.stringify(vector.authority, null, 2) }}</pre>
      </article>
    </details>
  </section>
</template>
<style scoped lang="scss">
pre {
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}
</style>
