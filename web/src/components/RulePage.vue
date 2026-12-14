<script setup lang="ts">
import { computed, defineAsyncComponent, ref, watch } from "vue";
import { loadRule, type Rule } from "../lib/content";
import RuleStatusBadge from "./RuleStatusBadge.vue";
import SourceBasisBadge from "./SourceBasisBadge.vue";
import UnitValue from "./UnitValue.vue";
import InteractiveExample from "./InteractiveExample.vue";
import AhuSchematic from "./AhuSchematic.vue";
import LogicDiagram from "./LogicDiagram.vue";
import InputEligibility from "./InputEligibility.vue";
import LanguageTabs from "./LanguageTabs.vue";
import sources from "../data/generated/sources.json";
import crosswalk from "../data/generated/crosswalk.json";
import matrix from "../../public/conformance.json";
import OperatingStates from "./OperatingStates.vue";
const LbnlIllustration = defineAsyncComponent(
  () => import("./LbnlIllustration.vue"),
);
const illustrationOpened = ref(false);
function openIllustration(event: Event) {
  illustrationOpened.value ||= (event.currentTarget as HTMLDetailsElement).open;
}
const props = defineProps<{ ruleId: string; imperial: boolean }>();
const rule = ref<Rule | null>(null);
const error = ref("");
const language = ref<keyof Rule["implementations"]>("python");
const highlighted = ref("");
const sourceInfo = (id: string) =>
  sources.sources.find((source) => source.id === id);
const languageCell = computed(
  () =>
    matrix.rules.find((item) => item.id === props.ruleId)?.languages[
      language.value
    ],
);
watch(
  () => props.ruleId,
  async (id) => {
    illustrationOpened.value = false;
    try {
      rule.value = await loadRule(id);
    } catch (failure) {
      error.value = String(failure);
    }
  },
  { immediate: true },
);
function download(value: unknown, filename: string) {
  const url = URL.createObjectURL(
    new Blob([JSON.stringify(value, null, 2)], { type: "application/json" }),
  );
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  anchor.click();
  URL.revokeObjectURL(url);
}
async function copy() {
  await navigator.clipboard.writeText(rule.value?.code[language.value] ?? "");
}
</script>
<template>
  <p v-if="error" role="alert">
    {{ error }}
  </p>
  <article v-else-if="rule">
    <p class="eyebrow">{{ rule.family }} · {{ rule.equipment.join(", ") }}</p>
    <h1>{{ rule.title }}</h1>
    <code>{{ rule.id }}</code>
    <RuleStatusBadge :status="rule.status" :revision="rule.revision" />
    <ul>
      <li v-for="source in rule.sources" :key="source.id">
        <SourceBasisBadge :basis="source.basis" />
        <a :href="sourceInfo(source.id)?.url || undefined">{{
          sourceInfo(source.id)?.citation || source.id
        }}</a>
        ·
        {{ source.locator }}
      </li>
    </ul>
    <h2>What it detects</h2>
    <p>{{ rule.summary }}</p>
    <h3>Why it matters</h3>
    <p>{{ rule.whyItMatters }}</p>
    <h2>When to assess</h2>
    <p>{{ rule.applicability.limitations }}</p>
    <p>Run proof: {{ rule.applicability.requiredGates.join(", ") }}</p>
    <details v-if="rule.family === 'g36.mzvav'">
      <summary>See this condition in the operating-state system</summary>
      <OperatingStates :rule-id="rule.id" />
    </details>
    <h2>Measurements in context</h2>
    <AhuSchematic
      :roles="rule.figureData.equipment.highlightRoles"
      :text-alternative="rule.figureData.equipment.textAlternative"
      :highlighted="highlighted"
    />
    <details
      v-if="
        [
          'g36.mzvav.fc06',
          'g36.mzvav.fc08',
          'g36.mzvav.fc10',
          'g36.mzvav.fc13',
          'g36.mzvav.fc14',
        ].includes(rule.id)
      "
      @toggle="openIllustration"
    >
      <summary>
        {{
          rule.id === "g36.mzvav.fc13"
            ? "Explore a published LBNL stuck-valve illustration"
            : "Explore a published LBNL observational illustration"
        }}
      </summary>
      <LbnlIllustration
        v-if="illustrationOpened"
        :key="rule.id"
        :rule-id="rule.id"
        :imperial="imperial"
      />
    </details>
    <h2>Equation</h2>
    <!-- HTML is produced at build time by KaTeX with trust:false from validated cards. -->
    <!-- eslint-disable-next-line vue/no-v-html -->
    <div class="table-scroll" v-html="rule.mathHtml" />
    <details>
      <summary>Copyable LaTeX</summary>
      <code>{{ rule.math.latex }}</code>
    </details>
    <h2>Logic</h2>
    <p>
      Read each operator as a combination of its input nodes. Temporal stages
      apply before confirmation.
    </p>
    <LogicDiagram :graph="rule.figureData.logic.graph" />
    <InputEligibility
      v-if="rule.figureData.logic.eligibility"
      :graph="rule.figureData.logic.eligibility.graph"
      :math-html="rule.eligibilityMathHtml || ''"
    />
    <div class="table-scroll">
      <table>
        <caption>
          Symbols and quantities
        </caption>
        <thead>
          <tr>
            <th>Symbol</th>
            <th>Meaning</th>
            <th>Unit</th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="symbol in rule.math.symbols"
            :key="symbol.symbol"
            tabindex="0"
            @mouseenter="highlighted = symbol.role || symbol.parameter || ''"
            @mouseleave="highlighted = ''"
            @focus="highlighted = symbol.role || symbol.parameter || ''"
            @blur="highlighted = ''"
          >
            <!-- eslint-disable-next-line vue/no-v-html -->
            <td v-html="rule.symbolHtml[symbol.symbol]" />
            <td>
              {{ symbol.meaning
              }}<span v-if="symbol.stage"> ({{ symbol.stage }})</span>
            </td>
            <td>{{ symbol.unit }}</td>
          </tr>
        </tbody>
      </table>
    </div>
    <h2>Timing example</h2>
    <p>
      Unknown intervals are unassessed. Confirmation begins after the required
      elapsed duration; it does not add fault time retroactively.
    </p>
    <InteractiveExample
      v-if="
        rule.vectors.length &&
        rule.implementations.rust.path &&
        rule.implementations.rust.status !== 'not_implemented'
      "
      :rule="rule"
      :imperial="imperial"
    />
    <p v-else>
      Interactive evaluation awaits a native Rust implementation. The worked
      vectors and available language implementations remain available below.
    </p>
    <h2>Parameters</h2>
    <p>Display units can change. Evaluation always uses canonical SI values.</p>
    <div class="table-scroll">
      <table>
        <thead>
          <tr>
            <th>Parameter</th>
            <th>Default</th>
            <th>Range (SI)</th>
            <th>Source</th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="parameter in rule.parameters"
            :key="parameter.name"
            :class="{ 'point-highlighted': highlighted === parameter.name }"
          >
            <td>
              {{ parameter.name }}
              <p>{{ parameter.description }}</p>
            </td>
            <td>
              <UnitValue
                :value="parameter.default"
                :unit="parameter.unit"
                :imperial="imperial"
              />
            </td>
            <td>{{ parameter.min }}–{{ parameter.max }}</td>
            <td>{{ parameter.defaultSource }}</td>
          </tr>
        </tbody>
      </table>
    </div>
    <h2>False positives and limits</h2>
    <ul>
      <li v-for="note in rule.falsePositiveNotes" :key="note">
        {{ note }}
      </li>
    </ul>
    <h2>Likely causes and next checks</h2>
    <ul>
      <li v-for="cause in rule.likelyCauses" :key="cause">
        {{ cause }}
      </li>
    </ul>
    <h3>Next checks</h3>
    <ol>
      <li v-for="check in rule.nextChecks" :key="check">{{ check }}</li>
    </ol>
    <h2>Variants</h2>
    <p v-if="!rule.variants.length">
      No variant crosswalk has been reviewed yet.
    </p>
    <ul v-else>
      <li v-for="variant in rule.variants" :key="variant">
        {{ variant }}
      </li>
    </ul>
    <article
      v-for="idea in crosswalk.filter((idea) => idea.cards.includes(rule!.id))"
      :key="idea.faultIdea"
    >
      <h3>{{ idea.faultIdea }}</h3>
      <section v-for="variant in idea.externalVariants" :key="variant.id">
        <a :href="variant.url"
          >{{ variant.id }} at the pinned upstream commit</a
        >
        <p v-if="!variant.cardAvailable">
          The upstream reference is available; its OBA card is still being
          authored.
        </p>
        <ul>
          <li v-for="difference in variant.differences" :key="difference">
            {{ difference }}
          </li>
        </ul>
      </section>
    </article>
    <h2>Implementations</h2>
    <LanguageTabs v-model="language" />
    <section
      id="code-panel"
      role="tabpanel"
      :aria-labelledby="`code-${language}`"
      tabindex="0"
    >
      <p>
        {{ languageCell?.status || rule.implementations[language]?.status }} ·
        {{
          rule.implementations[language]?.reason ||
          rule.implementations[language]?.notes
        }}
      </p>
      <p v-if="languageCell">{{ languageCell.reason }}</p>
      <template v-if="rule.code[language]">
        <button @click="copy">Copy code</button
        ><a
          :href="`https://github.com/ACE-IoT-Solutions/open-building-analytics-wg/blob/main/${rule.implementations[language]?.path}`"
          >Repository file</a
        >
        <!-- HTML is produced at build time by Shiki, escaping implementation source. -->
        <!-- eslint-disable-next-line vue/no-v-html -->
        <div class="table-scroll" v-html="rule.codeHtml[language]" />
      </template>
    </section>
    <h2>Golden vectors</h2>
    <ul>
      <li v-for="item in rule.vectors" :key="item.case.id">
        {{ item.case.title }} ({{ item.case.kind }})
        <button @click="download(item, `${rule.id}-${item.case.id}.json`)">
          Download vector
        </button>
        <span
          v-for="filename in ['input.csv', 'case.json', 'expected.json']"
          :key="filename"
        >
          ·
          <a
            :href="`./vectors/${rule.id}/${item.case.id}/${filename}`"
            download
            >{{ filename }}</a
          ></span
        >
      </li>
    </ul>
    <details>
      <summary>Worked-example derivation and notes</summary>
      <!-- Raw HTML is disabled in the fixed build-time markdown renderer. -->
      <!-- eslint-disable-next-line vue/no-v-html -->
      <div v-html="rule.notesHtml" />
    </details>
    <p>{{ rule.licenceNote }}</p>
  </article>
  <p v-else role="status">Loading rule…</p>
</template>
