<script setup lang="ts">
import { onMounted, shallowRef } from "vue";
import { loadCatalog, type Catalog } from "../lib/catalog";
import { runtimeEvidence } from "../lib/economizerRequirements";
import mapping from "../data/economizer-requirements.json";
const catalog = shallowRef<Catalog>();
const error = shallowRef("");
onMounted(async () => {
  try {
    catalog.value = await loadCatalog();
  } catch {
    error.value =
      "Runtime evidence could not be loaded. Follow each rule for its implementation table.";
  }
});
</script>
<template>
  <article>
    <p><a href="#families/aircx">Completed-window family guide</a></p>
    <h1>{{ mapping.title }}</h1>
    <p>{{ mapping.scope }}</p>
    <p>
      <a :href="mapping.sourceUrl">{{ mapping.locator }}</a>
    </p>
    <p>{{ mapping.sourceReview }}</p>
    <p>{{ mapping.ieccStatus }}</p>
    <p v-if="error" role="status">{{ error }}</p>
    <p v-else-if="!catalog" role="status">Loading runtime evidence…</p>
    <p v-else>
      Runtime evidence below comes from the current conformance catalog. A
      verified implementation cell describes its test evidence; each rule's
      draft status and the source-review limits above remain separate.
    </p>
    <section v-for="category in mapping.categories" :key="category.id">
      <h2>{{ category.title }}</h2>
      <p>Requirement category: {{ category.requirement }}</p>
      <p>{{ category.coverage }}</p>
      <p>{{ category.limits }}</p>
      <ul>
        <li v-for="id in category.relatedRules" :key="id">
          <a :href="`#rules/${id}`">{{ id }}</a>
          <p v-if="catalog">
            {{ runtimeEvidence(catalog.rules.find((rule) => rule.id === id)) }}
          </p>
        </li>
      </ul>
    </section>
  </article>
</template>
