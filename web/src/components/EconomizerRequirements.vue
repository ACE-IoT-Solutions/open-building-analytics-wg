<script setup lang="ts">
import mapping from "../data/economizer-requirements.json";
</script>
<template>
  <article>
    <p><a href="#families/aircx">Completed-window family guide</a></p>
    <h1>{{ mapping.title }}</h1>
    <p>{{ mapping.scope }}</p>
    <p>
      <a :href="mapping.sourceUrl">{{ mapping.locator }}</a>
    </p>
    <section v-for="category in mapping.categories" :key="category.id">
      <h2>{{ category.title }}</h2>
      <p>Requirement category: {{ category.requirement }}</p>
      <p>{{ category.limits }}</p>
      <ul>
        <li v-for="id in category.relatedRules" :key="id">
          <a :href="`#rules/${id}`">{{ id }}</a>
        </li>
      </ul>
    </section>
    <p>{{ mapping.ieccStatus }}</p>
  </article>
</template>
