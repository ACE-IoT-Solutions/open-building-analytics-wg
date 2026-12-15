<script setup lang="ts">
import { computed, defineAsyncComponent, nextTick, ref, watch } from "vue";
import { lessons } from "../lib/lessons";
import sources from "../data/generated/sources.json";
import SourceBasisBadge from "./SourceBasisBadge.vue";
import AhuSchematic from "./AhuSchematic.vue";
import OperatingStates from "./OperatingStates.vue";
import LessonDemo from "./LessonDemo.vue";
import LessonFigure from "./LessonFigure.vue";
import CusumHandChart from "./CusumHandChart.vue";
import type { CusumHandFigure } from "../lib/lessons";
import GlossaryLink from "./GlossaryLink.vue";
import { glossaryRuns } from "../lib/glossary";
const props = defineProps<{ path: string; imperial: boolean }>();
const LbnlFpuIllustration = defineAsyncComponent(
  () => import("./LbnlFpuIllustration.vue"),
);
const fpuOpened = ref(false);
const lesson = computed(() =>
  lessons.find((item) => item.id === props.path.split("/")[0]),
);
const presentedSections = computed(() => {
  const seen = new Set<string>();
  return (
    lesson.value?.sections.map((section) => ({
      ...section,
      paragraphs: section.body.map((text) => glossaryRuns(text, seen)),
    })) || []
  );
});
const sourceInfo = (id: string) =>
  sources.sources.find((item) => item.id === id);
watch(
  () => lesson.value?.id,
  () => {
    fpuOpened.value = false;
  },
);
watch(
  () => props.path,
  async () => {
    await nextTick();
    const section = props.path.split("/")[1];
    if (section)
      document.getElementById(section)?.scrollIntoView({ block: "start" });
  },
  { immediate: true },
);
</script>
<template>
  <section v-if="!path">
    <p class="eyebrow">Learning path · {{ lessons.length }} lessons</p>
    <h1>Read the evidence behind a finding</h1>
    <p>
      Lessons connect a physical question with inspectable evidence. Available
      native examples and pre-native hand-only lessons are labeled separately.
    </p>
    <ol class="lesson-list">
      <li v-for="item in lessons" :key="item.id">
        <h2>
          <a :href="`#learn/${item.id}`">{{ item.title }}</a>
        </h2>
        <p>{{ item.summary }}</p>
      </li>
    </ol>
    <p>
      Lessons distinguish implemented native examples from transfer exercises
      and future equipment-family gaps. Authored content is not a commissioned
      sequence.
    </p>
  </section>
  <article v-else-if="lesson" :key="lesson.id">
    <a href="#learn">All lessons</a>
    <p class="eyebrow">
      Original explanation · revision {{ lesson.revision }} ·
      {{ lesson.status }}
    </p>
    <h1>{{ lesson.title }}</h1>
    <p>{{ lesson.summary }}</p>
    <p
      v-if="lesson.status === 'pre-native' && lesson.id === 'cusum'"
      role="note"
    >
      Pre-native teaching draft: only frozen hand presets are interactive. No
      VPACC native evaluator, fitted baseline or live diagnostic assessment is
      available.
    </p>
    <p v-else-if="lesson.status === 'pre-native'" role="note">
      Pre-native teaching draft: read-only authored figures and literal hand
      evidence are available. No AIRCx native evaluator or live assessment is
      available.
    </p>
    <aside
      v-if="lesson.status === 'native-commissioned-batch'"
      aria-label="Native commissioned VPACC batches"
    >
      <p>
        VPACC channel pages provide fresh native Rust batches with signed S/T,
        commissioned limits, current error/score, warmup and reset evidence.
        Explicit hardware, structural/thermal qualification, occupancy grammar
        and calibration are required. The frozen hand figures below remain
        teaching evidence, not a fitted baseline or generic streaming demo.
      </p>
      <ul>
        <li v-for="id in lesson.nativeRules" :key="id">
          <a :href="`#rules/${id}`"
            >{{ id }} · native commissioned batch workspace</a
          >
        </li>
      </ul>
    </aside>
    <aside
      v-if="lesson.status === 'native-completed-window'"
      aria-label="Native completed-window examples"
    >
      <p>
        These condition pages use the native Rust worker with explicit
        commissioned JSON binding and exact ten-field results. The corresponding
        Python API is separate from canonical raw/confirmed alarms.
      </p>
      <ul>
        <li v-for="id in lesson.nativeRules" :key="id">
          <a :href="`#rules/${id}`">{{ id }}</a>
        </li>
      </ul>
    </aside>
    <nav aria-label="Lesson sections">
      <a
        v-for="section in lesson.sections"
        :key="section.id"
        :href="`#learn/${lesson.id}/${section.id}`"
        >{{ section.heading }}</a
      >
    </nav>
    <section
      v-for="section in presentedSections"
      :id="section.id"
      :key="section.id"
      class="lesson-section"
    >
      <h2>{{ section.heading }}</h2>
      <p v-for="(paragraph, index) in section.paragraphs" :key="index">
        <template v-for="(run, part) in paragraph" :key="part"
          ><GlossaryLink v-if="run.term" :term="run.term">{{
            run.text
          }}</GlossaryLink
          ><template v-else>{{ run.text }}</template></template
        >
      </p>
      <figure v-if="section.figure">
        <figcaption>{{ section.figure.caption }}</figcaption>
        <OperatingStates v-if="section.figure.kind === 'states'" />
        <AhuSchematic
          v-else-if="section.figure.kind === 'ahu'"
          :roles="section.figure.roles"
          :text-alternative="section.figure.alt"
          highlighted=""
        />
        <CusumHandChart
          v-else-if="section.figure.kind === 'cusum-hand'"
          :figure="section.figure as CusumHandFigure"
        />
        <LessonFigure v-else :figure="section.figure" />
        <p>{{ section.figure.alt }}</p>
      </figure>
      <details
        v-if="section.observationFixture === 'lbnl-fpu-fault-free'"
        @toggle="fpuOpened = ($event.currentTarget as HTMLDetailsElement).open"
      >
        <summary>
          Inspect a source-pinned FPU observation crop, without a VPACC
          assessment
        </summary>
        <LbnlFpuIllustration v-if="fpuOpened" :imperial="imperial" />
      </details>
      <ul v-if="section.sourceRefs" aria-label="Section evidence">
        <li
          v-for="reference in section.sourceRefs"
          :key="reference.id + reference.locator"
        >
          <a :href="sourceInfo(reference.id)?.url">{{ reference.id }}</a>:
          {{ reference.locator }}
        </li>
      </ul>
      <aside
        v-if="section.workedExample"
        class="worked-reasoning"
        aria-label="Worked reasoning"
      >
        <h3>Work through an example</h3>
        <p>{{ section.workedExample.prompt }}</p>
        <ol>
          <li v-for="step in section.workedExample.reasoning" :key="step">
            {{ step }}
          </li>
        </ol>
        <p>{{ section.workedExample.answer }}</p>
      </aside>
      <div v-if="section.demo" class="lesson-demo">
        <h3>Try the rule</h3>
        <p>{{ section.demo.instruction }}</p>
        <p>
          <a :href="`#rules/${section.demo.ruleId}`"
            >Read the complete rule and current conformance evidence</a
          >
        </p>
        <LessonDemo :rule-id="section.demo.ruleId" :imperial="imperial" />
      </div>
    </section>
    <h2>Sources and scope</h2>
    <p>
      <a href="#rules">Browse rule capabilities</a> and
      <a href="#conformance">inspect the current conformance matrix</a>.
      Original teaching examples illustrate the stated assumptions. Rule pages
      identify source variants, reviewed vectors and execution limits.
    </p>
    <ul>
      <li v-for="id in lesson.sources" :key="id">
        <SourceBasisBadge :basis="sourceInfo(id)?.basis || 'oba-original'" />
        <a v-if="sourceInfo(id)?.url" :href="sourceInfo(id)?.url">{{
          sourceInfo(id)?.citation
        }}</a>
        <span v-else>{{ sourceInfo(id)?.citation || id }}</span>
      </li>
    </ul>
  </article>
  <section v-else>
    <h1>Lesson not found</h1>
    <a href="#learn">Browse lessons</a>
  </section>
</template>
<style scoped lang="scss">
.lesson-section {
  scroll-margin-top: 1rem;
}
figure {
  margin: 1.5rem 0;
}
figcaption {
  font-weight: 700;
}
.worked-reasoning {
  padding: 1rem 1.5rem;
  border-left: 0.25rem solid var(--oba-brand-cyan);
  background: var(--oba-bg-panel);
}
.worked-reasoning h3 {
  margin-top: 0;
}
.lesson-list {
  padding-left: 1.5rem;
}
</style>
