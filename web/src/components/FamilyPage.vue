<script setup lang="ts">
import { computed, onMounted, ref, shallowRef } from "vue";
import { loadCatalog, type Catalog } from "../lib/catalog";
import RuleLibrary from "./RuleLibrary.vue";
const props = defineProps<{ familyId: string }>();
const catalog = shallowRef<Catalog>();
const error = ref("");
const family = computed(() =>
  catalog.value?.families.find((item) => item.id === props.familyId),
);
const sources = computed(
  () =>
    catalog.value?.sources.filter((item) =>
      family.value?.sourceIds.includes(item.id),
    ) || [],
);
onMounted(async () => {
  try {
    catalog.value = await loadCatalog();
  } catch (failure) {
    error.value = failure instanceof Error ? failure.message : String(failure);
  }
});
</script>
<template>
  <section>
    <p><a href="#rules">All rule families</a></p>
    <p v-if="error" role="alert">{{ error }}</p>
    <p v-else-if="!catalog" role="status">Loading the family guide…</p>
    <template v-else-if="family"
      ><p class="eyebrow">Family guide · {{ family.id }}</p>
      <h1>{{ family.title }}</h1>
      <p>{{ family.scope }}</p>
      <p v-if="family.id === 'aircx'">
        <a href="#learn/aircx-completed-windows"
          >Learn to read completed-window evidence</a
        >
        ·
        <a href="#requirements/economizer"
          >Inspect requirements and coverage gaps</a
        >
      </p>
      <h2>Scope and limits</h2>
      <ul>
        <li v-for="limit in family.limits" :key="limit">{{ limit }}</li>
      </ul>
      <details>
        <summary>Sources used by this family's cards</summary>
        <p>
          Each card identifies which witness governs its equation and which
          records supply context or named variants.
        </p>
        <ul>
          <li v-for="source in sources" :key="source.id">
            <a :href="source.url">{{ source.citation }}</a>
            <code>{{ source.id }}</code><span v-if="source.status">
              · {{ source.status }}</span
            >
          </li>
        </ul>
      </details>
      <RuleLibrary
        :catalog="catalog"
        :fixed-family="family.id"
        embedded /></template
    ><template v-else
      ><h1>Family not found</h1>
      <p>The catalog has no authored family with this identifier.</p></template
    >
  </section>
</template>
