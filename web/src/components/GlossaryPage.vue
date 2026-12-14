<script setup lang="ts">
import { computed } from "vue";
import { glossary, glossaryAuthority } from "../data/glossary";
import { lessons } from "../lib/lessons";
const props = defineProps<{ termId: string }>();
const selected = computed(() =>
  glossary.find((entry) => entry.id === props.termId),
);
const visible = computed(() => (selected.value ? [selected.value] : glossary));
const title = (id: string) =>
  lessons.find((lesson) => lesson.id === id)?.title || id;
</script>
<template>
  <section v-if="termId && !selected">
    <h1>Glossary term not found</h1>
    <a href="#glossary">Browse the vocabulary</a>
  </section>
  <article v-else>
    <a v-if="selected" href="#glossary">All glossary terms</a>
    <h1>{{ selected?.term || "Glossary" }}</h1>
    <p>
      This is a presentation of the authoritative specification vocabulary, not
      a second set of definitions. Rule and source-profile pages retain their
      explicit assessment semantics.
    </p>
    <p>
      <a v-if="glossaryAuthority.url" :href="glossaryAuthority.url"
        >Read the authoritative Vocabulary table</a
      ><span v-else>{{ glossaryAuthority.path }}</span>
    </p>
    <details>
      <summary>Vocabulary source identity</summary>
      <p class="hash">SHA256 {{ glossaryAuthority.sha256 }}</p>
    </details>
    <nav v-if="!selected" aria-label="Glossary terms">
      <a
        v-for="entry in glossary"
        :key="entry.id"
        :href="`#glossary/${entry.id}`"
        >{{ entry.term }}</a
      >
    </nav>
    <section v-for="entry in visible" :key="entry.id">
      <h2 v-if="!selected">
        <a :href="`#glossary/${entry.id}`">{{ entry.term }}</a>
      </h2>
      <p>{{ entry.definition }}</p>
      <p>Read this term in context:</p>
      <ul>
        <li v-for="id in entry.lessonIds" :key="id">
          <a :href="`#learn/${id}`">{{ title(id) }}</a>
        </li>
      </ul>
    </section>
  </article>
</template>
<style scoped lang="scss">
.hash {
  overflow-wrap: anywhere;
}
nav {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
  margin-block: 1rem;
}
</style>
