<script setup lang="ts">
import { ref, watch } from "vue";
import { useRoute } from "./lib/router";
import rules from "./data/generated/rules.json";
import RulePage from "./components/RulePage.vue";
import RuleStatusBadge from "./components/RuleStatusBadge.vue";
import ConformancePage from "./components/ConformancePage.vue";
import LearnPage from "./components/LearnPage.vue";
import specVersion from "../../spec/VERSION?raw";
const route = useRoute();
const search = ref("");
const theme = ref(localStorage.getItem("oba-theme") || "dark");
const units = ref(localStorage.getItem("oba-units") || "SI");
watch(
  theme,
  (value) => {
    document.documentElement.dataset.aceTheme = value;
    localStorage.setItem("oba-theme", value);
  },
  { immediate: true },
);
watch(units, (value) => localStorage.setItem("oba-units", value));
</script>
<template>
  <a class="skip" href="#main">Skip to content</a>
  <header>
    <a href="#rules" class="brand">Open Building Analytics</a>
    <p>Understand the rule. Inspect the evidence. Investigate the building.</p>
    <nav aria-label="Main">
      <a href="#learn">Learn</a><a href="#rules">Rule library</a
      ><a href="#conformance">Conformance</a><a href="#about">About</a>
    </nav>
    <div class="preferences">
      <label
        >Theme
        <select v-model="theme">
          <option value="dark">Dark</option>
          <option value="light">Light</option>
        </select></label
      ><label
        >Units
        <select v-model="units">
          <option>SI</option>
          <option>Imperial</option>
        </select></label
      >
    </div>
  </header>
  <main id="main" tabindex="-1">
    <RulePage
      v-if="route.page === 'rules' && route.id"
      :key="route.id"
      :rule-id="route.id"
      :imperial="units === 'Imperial'"
    />
    <section v-else-if="route.page === 'rules'">
      <p class="eyebrow">Reference library · spec {{ specVersion.trim() }}</p>
      <h1>From a signal to a question worth asking</h1>
      <p>
        These rules show how measurements, time and thresholds become screening
        evidence.
      </p>
      <label
        >Find a rule
        <input
          v-model="search"
          type="search"
          placeholder="Pressure, state, sensor…"
      /></label>
      <div class="cards">
        <article
          v-for="rule in rules.filter((item) =>
            `${item.title} ${item.id}`
              .toLowerCase()
              .includes(search.toLowerCase()),
          )"
          :key="rule.id"
        >
          <RuleStatusBadge :status="rule.status" :revision="rule.revision" />
          <h2>
            <a :href="`#rules/${rule.id}`">{{ rule.title }}</a>
          </h2>
          <code>{{ rule.id }}</code>
          <p>{{ rule.summary }}</p>
        </article>
      </div>
    </section>
    <section v-else-if="route.page === 'about'">
      <h1>Building analytics you can inspect</h1>
      <p>
        Educational reference implementations and screening rules. They support
        investigation; they do not replace commissioned controls or establish
        compliance.
      </p>
      <p>
        Every rule has a source record, explicit limitations and independently
        authored test vectors. Draft status means source review is still open.
      </p>
      <a href="https://github.com/ACE-IoT-Solutions/open-building-analytics-wg"
        >Source and contribution guide</a
      >
    </section>
    <ConformancePage v-else-if="route.page === 'conformance'" />
    <LearnPage
      v-else-if="route.page === 'learn'"
      :path="route.id"
      :imperial="units === 'Imperial'"
    />
    <section v-else>
      <h1>{{ route.page }}</h1>
      <p>
        This section is still being authored. Browse the reviewed rule cards or
        the learning path to inspect the available examples.
      </p>
      <a href="#rules">Browse rules</a>
    </section>
  </main>
  <footer>
    Educational screening output · SI evaluation · Explicit unknowns · Original
    explanations ·
    <a href="./licenses/THIRD_PARTY_NOTICES.md">Licenses and notices</a>
  </footer>
</template>
