<script setup lang="ts">
import { computed, onMounted, reactive, ref, shallowRef } from "vue";
import {
  emptyFilters,
  filterRules,
  loadCatalog,
  missingRoles,
  type Catalog,
} from "../lib/catalog";
import RuleStatusBadge from "./RuleStatusBadge.vue";
const props = defineProps<{
  catalog?: Catalog;
  fixedFamily?: string;
  embedded?: boolean;
}>();
const loaded = shallowRef<Catalog>();
const error = ref("");
const catalog = computed(() => props.catalog || loaded.value);
const filters = reactive(emptyFilters());
filters.family = props.fixedFamily || "";
const selectedColumns = ref<string[]>([]);
const columns = computed(() => new Set(selectedColumns.value));
const visible = computed(() =>
  filterRules(catalog.value?.rules || [], filters, columns.value),
);
const facets = computed(() => {
  const rules = catalog.value?.rules || [];
  const unique = (items: string[]) => [...new Set(items)].sort();
  return {
    equipment: unique(rules.flatMap((r) => r.equipment)),
    categories: unique(rules.map((r) => r.category)),
    statuses: unique(rules.map((r) => r.status)),
    ideas: unique(rules.flatMap((r) => r.faultIdeas)),
  };
});
function reset() {
  Object.assign(filters, emptyFilters(), { family: props.fixedFamily || "" });
  selectedColumns.value = [];
}
onMounted(async () => {
  if (!props.catalog) {
    try {
      loaded.value = await loadCatalog();
    } catch (failure) {
      error.value =
        failure instanceof Error ? failure.message : String(failure);
    }
  }
});
</script>
<template>
  <section class="rule-library">
    <p v-if="error" role="alert">{{ error }}</p>
    <p v-else-if="!catalog" role="status">Loading the rule catalog…</p>
    <template v-else>
      <template v-if="!embedded"
        ><p class="eyebrow">
          Reference library · spec {{ catalog.specVersion }}
        </p>
        <h1>From a signal to a question worth asking</h1>
        <p>
          These rules show how measurements, time and thresholds become
          screening evidence.
        </p></template
      >
      <h2 v-else>Rule cards</h2>
      <nav
        v-if="!embedded"
        aria-label="Browse rule families"
        class="family-browse"
      >
        <a
          v-for="family in catalog.families"
          :key="family.id"
          :href="`#families/${family.id}`"
          >{{ family.title }} <span>({{ family.ruleIds.length }})</span></a
        >
      </nav>
      <form class="catalog-filters" aria-label="Rule filters" @submit.prevent>
        <label class="catalog-search"
          >Find a rule<input
            v-model="filters.search"
            type="search"
            placeholder="Pressure, state, sensor…"
        /></label>
        <label v-if="!fixedFamily"
          >Family<select v-model="filters.family" aria-label="Family">
            <option value="">All families</option>
            <option
              v-for="family in catalog.families"
              :key="family.id"
              :value="family.id"
            >
              {{ family.title }}
            </option>
          </select></label
        >
        <label
          >Equipment<select v-model="filters.equipment" aria-label="Equipment">
            <option value="">All equipment</option>
            <option v-for="name in facets.equipment" :key="name">
              {{ name }}
            </option>
          </select></label
        >
        <label
          >Category<select v-model="filters.category" aria-label="Category">
            <option value="">All categories</option>
            <option v-for="name in facets.categories" :key="name">
              {{ name }}
            </option>
          </select></label
        >
        <label
          >Requires role<select
            v-model="filters.role"
            aria-label="Requires role"
          >
            <option value="">Any required role</option>
            <option
              v-for="role in catalog.roles"
              :key="role.name"
              :value="role.name"
            >
              {{ role.name }}
            </option>
          </select></label
        >
        <label
          >Review status<select
            v-model="filters.status"
            aria-label="Review status"
          >
            <option value="">Any review status</option>
            <option v-for="name in facets.statuses" :key="name">
              {{ name }}
            </option>
          </select></label
        >
        <label
          >Vector-verified language<select
            v-model="filters.language"
            aria-label="Vector-verified language"
          >
            <option value="">Any language</option>
            <option v-for="name in catalog.languages" :key="name">
              {{ name }}
            </option>
          </select></label
        >
        <label
          >Fault idea<select v-model="filters.idea" aria-label="Fault idea">
            <option value="">Any fault idea</option>
            <option v-for="name in facets.ideas" :key="name">{{ name }}</option>
          </select></label
        >
        <button type="button" @click="reset">Reset filters and columns</button>
      </form>
      <p class="catalog-note">
        Language availability uses fresh vector evidence from the conformance
        matrix. Card review status and qualified building bindings are separate.
      </p>
      <details class="point-checklist panel">
        <summary>Which declared columns do I have?</summary>
        <p id="column-scope">
          This checklist compares declared required column names only. It does
          not establish qualified equipment bindings, units, fan proof,
          operating state, complete windows or an assessment. Role units below
          are canonical SI.
        </p>
        <div class="point-options">
          <label
            v-for="role in catalog.roles"
            :key="role.name"
            class="point-option"
            ><input
              v-model="selectedColumns"
              type="checkbox"
              :value="role.name"
              :aria-describedby="'column-scope'"
            /><span
              ><code>{{ role.name }}</code>
              <small>({{ role.unit }})</small></span
            ></label
          >
        </div>
        <label class="columns-only"
          ><input v-model="filters.columnsOnly" type="checkbox" />Show only
          cards with all required columns selected</label
        >
      </details>
      <p class="catalog-count" role="status" aria-live="polite">
        {{ visible.length }} of {{ catalog.rules.length }} rule cards match.
      </p>
      <p v-if="!visible.length">
        No cards match these metadata filters. Change the filters or add the
        declared columns; this does not produce a building assessment.
      </p>
      <div class="cards catalog-cards">
        <article v-for="rule in visible" :key="rule.id" :data-rule-id="rule.id">
          <RuleStatusBadge
            :status="rule.status"
            :revision="rule.revision"
          /><component :is="embedded ? 'h3' : 'h2'"
            ><a :href="rule.links.page">{{ rule.title }}</a></component
          ><code>{{ rule.id }}</code>
          <p>{{ rule.summary }}</p>
          <p class="catalog-languages">
            Fresh vector evidence:
            {{
              rule.verifiedLanguages.length
                ? rule.verifiedLanguages.join(", ")
                : "none"
            }}.
          </p>
          <p
            v-if="selectedColumns.length || filters.columnsOnly"
            class="column-result"
          >
            {{
              missingRoles(rule, columns).length
                ? `Missing declared columns: ${missingRoles(rule, columns).join(", ")}`
                : "All declared columns selected; qualified bindings and usable evidence still need checking."
            }}
          </p>
          <p><a :href="rule.links.family">Family scope and limits</a></p>
        </article>
      </div>
      <p>
        <a href="./rules.json">Machine-readable catalog</a> ·
        <a href="./agent-guide.html">Agent guide</a>
      </p>
    </template>
  </section>
</template>
<style scoped lang="scss">
.catalog-filters {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 240px), 1fr));
  gap: 1rem;
  margin-block: 1.5rem;
  align-items: end;
}
.catalog-filters label {
  display: grid;
  min-width: 0;
  gap: 0.35rem;
}
.catalog-filters input,
.catalog-filters select {
  width: 100%;
  min-width: 0;
}
.catalog-search {
  grid-column: 1/-1;
}
.family-browse {
  gap: 1rem;
}
.catalog-note {
  max-width: 70ch;
}
.point-options {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 290px), 1fr));
  gap: 0.8rem;
  margin-block: 1rem;
}
.point-option {
  display: grid;
  grid-template-columns: 1.2rem minmax(0, 1fr);
  align-items: start;
  gap: 0.6rem;
}
.point-option input,
.columns-only input {
  margin-top: 0.35rem;
}
.point-option code,
.column-result {
  overflow-wrap: anywhere;
}
.columns-only {
  margin-top: 1rem;
}
.catalog-cards {
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 260px), 1fr));
}
.catalog-cards article {
  min-width: 0;
}
.catalog-languages {
  font-size: 0.9rem;
}
</style>
