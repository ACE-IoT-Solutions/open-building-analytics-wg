<script setup lang="ts">
import { computed } from "vue";
import crosswalk from "../data/generated/crosswalk.json";

const props = defineProps<{ ruleId: string; variants: string[] }>();
const ideas = computed(() =>
  crosswalk.filter((idea) => idea.cards.includes(props.ruleId)),
);
</script>

<template>
  <section aria-label="Rule variants">
    <h2>Variants</h2>
    <p v-if="!variants.length && !ideas.length">
      No variant crosswalk has been reviewed yet.
    </p>
    <ul v-if="variants.length">
      <li v-for="variant in variants" :key="variant">{{ variant }}</li>
    </ul>
    <article v-for="idea in ideas" :key="idea.faultIdea">
      <h3>{{ idea.faultIdea }}</h3>
      <p>{{ idea.notes }}</p>
      <ul v-if="idea.cardDetails.some((card) => card.id !== ruleId)">
        <template v-for="card in idea.cardDetails" :key="card.id">
          <li v-if="card.id !== ruleId">
            <a :href="`#rules/${card.id}`">
              {{ card.id }}: {{ card.title }} ({{ card.status }})
            </a>
          </li>
        </template>
      </ul>
      <section v-for="variant in idea.externalVariants" :key="variant.id">
        <a :href="variant.url">
          {{ variant.id }} at the pinned upstream commit
        </a>
        <p v-if="variant.cardAvailable">
          <a :href="`#rules/${variant.id}`">
            OBA card: {{ variant.id }} ({{ variant.cardStatus }})
          </a>
        </p>
        <p v-else>
          The upstream reference is available; its OBA card is still being
          authored.
        </p>
        <ul>
          <li v-for="difference in variant.differences" :key="difference">
            {{ difference }}
          </li>
        </ul>
      </section>
      <section v-for="reference in idea.openControlLibrary" :key="reference.id">
        <h4>
          <a :href="reference.url">
            Open Control Library {{ reference.id }}: {{ reference.title }}
          </a>
        </h4>
        <p>
          Compared with
          <a :href="`#rules/${reference.cardId}`">{{ reference.cardId }}</a>.
        </p>
        <p>{{ reference.scope }}</p>
        <ul>
          <li v-for="difference in reference.differences" :key="difference">
            {{ difference }}
          </li>
        </ul>
      </section>
    </article>
  </section>
</template>
