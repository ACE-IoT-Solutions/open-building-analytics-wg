<script setup lang="ts">
import { onMounted, onUnmounted, ref, watch } from "vue";
import {
  themeChoice,
  resolvedTheme,
  readPreference,
  savePreference,
} from "./lib/appearance";
import SampleLab from "./components/SampleLab.vue";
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
const theme = ref(themeChoice(readPreference("oba-theme", "system")));
const units = ref(
  readPreference("oba-units", "SI") === "Imperial" ? "Imperial" : "SI",
);
const systemTheme = window.matchMedia("(prefers-color-scheme: dark)");
function applyTheme() {
  document.documentElement.dataset.aceTheme = resolvedTheme(
    theme.value,
    systemTheme.matches,
  );
}
watch(
  theme,
  (value) => {
    applyTheme();
    savePreference("oba-theme", value);
  },
  { immediate: true },
);
watch(units, (value) => savePreference("oba-units", value));
onMounted(() => systemTheme.addEventListener("change", applyTheme));
onUnmounted(() => systemTheme.removeEventListener("change", applyTheme));
function focusMain() {
  const main = document.getElementById("main");
  main?.focus({ preventScroll: true });
  main?.scrollIntoView({ block: "start" });
}
</script>
<template>
  <a class="skip" href="#main" @click.prevent="focusMain">Skip to content</a>
  <header class="app-header">
    <div class="app-header-inner">
      <a
        href="#samples"
        class="brand"
        aria-label="Open Building Analytics sample lab"
      >
        <svg class="brand-mark" viewBox="0 0 36 36" aria-hidden="true">
          <path
            d="M3 27V16h7v11M15 27V7h7v20M27 27V12h6v15"
            fill="none"
            stroke="currentColor"
            stroke-width="3"
          />
          <path d="M2 33h32" stroke="currentColor" stroke-width="2" />
        </svg>
        <span
          >Open Building <strong>Analytics</strong
          ><small>An ACE IoT initiative</small></span
        >
      </a>
      <nav class="main-nav" aria-label="Main">
        <a
          href="#samples"
          :aria-current="route.page === 'samples' ? 'page' : undefined"
          >Sample lab</a
        >
        <a
          href="#rules"
          :aria-current="
            route.page === 'rules' || route.page === 'families'
              ? 'page'
              : undefined
          "
          >Rule library</a
        >
        <a
          href="#learn"
          :aria-current="route.page === 'learn' ? 'page' : undefined"
          >Learn</a
        >
        <a
          href="#playground"
          :aria-current="route.page === 'playground' ? 'page' : undefined"
          >Playground</a
        >
        <a
          href="#conformance"
          :aria-current="route.page === 'conformance' ? 'page' : undefined"
          >Evidence</a
        >
        <a
          href="#glossary"
          :aria-current="route.page === 'glossary' ? 'page' : undefined"
          >Glossary</a
        >
        <a
          href="#about"
          :aria-current="route.page === 'about' ? 'page' : undefined"
          >About</a
        >
      </nav>
      <div class="preferences app-preferences">
        <label
          >Theme<select v-model="theme" aria-label="Theme">
            <option value="system">System</option>
            <option value="light">Light</option>
            <option value="dark">Dark</option>
          </select></label
        >
        <label
          >Units<select v-model="units" aria-label="Units">
            <option>SI</option>
            <option>Imperial</option>
          </select></label
        >
      </div>
    </div>
  </header>
  <main id="main" tabindex="-1">
    <SampleLab
      v-if="route.page === 'samples'"
      :sample-id="route.id"
      :imperial="units === 'Imperial'"
    />
    <RulePage
      v-else-if="route.page === 'rules' && route.id"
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
