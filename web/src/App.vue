<script setup lang="ts">
import { ref, watch } from "vue";
import { useRoute } from "./lib/router";
import PlaygroundPage from "./components/PlaygroundPage.vue";
import RulePage from "./components/RulePage.vue";
import RuleLibrary from "./components/RuleLibrary.vue";
import EconomizerRequirements from "./components/EconomizerRequirements.vue";
import FamilyPage from "./components/FamilyPage.vue";
import ConformancePage from "./components/ConformancePage.vue";
import LearnPage from "./components/LearnPage.vue";
import GlossaryPage from "./components/GlossaryPage.vue";
const route = useRoute();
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
function focusMain() {
  const main = document.getElementById("main");
  main?.focus({ preventScroll: true });
  main?.scrollIntoView({ block: "start" });
}
</script>
<template>
  <a class="skip" href="#main" @click.prevent="focusMain">Skip to content</a>
  <header>
    <a href="#rules" class="brand">Open Building Analytics</a>
    <p>Understand the rule. Inspect the evidence. Investigate the building.</p>
    <nav aria-label="Main">
      <a href="#learn">Learn</a><a href="#rules">Rule library</a
      ><a href="#playground">Playground</a><a href="#conformance">Conformance</a
      ><a href="#glossary">Glossary</a><a href="#about">About</a>
    </nav>
    <div class="preferences">
      <label
        >Theme
        <select v-model="theme" aria-label="Theme">
          <option value="dark">Dark</option>
          <option value="light">Light</option>
        </select></label
      ><label
        >Units
        <select v-model="units" aria-label="Units">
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
    <RuleLibrary v-else-if="route.page === 'rules'" />
    <FamilyPage
      v-else-if="route.page === 'families'"
      :key="route.id"
      :family-id="route.id"
    />
    <EconomizerRequirements
      v-else-if="route.page === 'requirements' && route.id === 'economizer'"
    />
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
      <p>
        ACE IoT Solutions has spearheaded this project and currently coordinates
        the repository. We welcome individual contributors and would love to
        work with other organizations on source review, independent examples and
        implementations.
      </p>
      <p>
        <a
          href="https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/blob/main/docs/governance.md"
          >Coordination and contribution</a
        >
      </p>
      <a href="https://github.com/ACE-IoT-Solutions/open-building-analytics-wg"
        >Source and contribution guide</a
      >
    </section>
    <PlaygroundPage v-else-if="route.page === 'playground'" />
    <ConformancePage v-else-if="route.page === 'conformance'" />
    <GlossaryPage v-else-if="route.page === 'glossary'" :term-id="route.id" />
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
