<script setup lang="ts">
import { computed, defineAsyncComponent, ref, watch } from "vue";
import { loadRule, type Rule } from "../lib/content";
import RuleStatusBadge from "./RuleStatusBadge.vue";
import SourceBasisBadge from "./SourceBasisBadge.vue";
import UnitValue from "./UnitValue.vue";
import InteractiveExample from "./InteractiveExample.vue";
import AhuSchematic from "./AhuSchematic.vue";
import LogicDiagram from "./LogicDiagram.vue";
import UnitaryFigures from "./UnitaryFigures.vue";
import SourceProfileDetails from "./SourceProfileDetails.vue";
import VpaccDefinition from "./VpaccDefinition.vue";
import InputEligibility from "./InputEligibility.vue";
import LanguageTabs from "./LanguageTabs.vue";
import ImplementationCode from "./ImplementationCode.vue";
import sources from "../data/generated/sources.json";
import crosswalk from "../data/generated/crosswalk.json";
import matrix from "../../public/conformance.json";
import OperatingStates from "./OperatingStates.vue";
const LbnlIllustration = defineAsyncComponent(
  () => import("./LbnlIllustration.vue"),
);
const LbnlFpuIllustration = defineAsyncComponent(
  () => import("./LbnlFpuIllustration.vue"),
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
    <p>
      {{ "vpacc" in rule.pipeline ? "Eligibility" : "Run proof" }}:
      {{ rule.applicability.requiredGates.join(", ") }}
    </p>
    <details v-if="rule.family === 'g36.mzvav'">
      <summary>See this condition in the operating-state system</summary>
      <OperatingStates :rule-id="rule.id" />
    </details>
    <h2>Measurements in context</h2>
    <SourceProfileDetails
      v-if="rule.sourceProfile"
      :rule="rule"
      :profile="rule.sourceProfile"
      :highlighted="highlighted"
    />
    <VpaccDefinition v-else-if="'vpacc' in rule.pipeline" :rule="rule" />
    <section
      v-else-if="'unitary' in rule.pipeline"
      aria-label="Unitary equipment context"
    >
      <p>{{ rule.figureData.equipment.textAlternative }}</p>
      <UnitaryFigures :figures="rule.unitaryFigures || []" />
      <p>
        This draft uses its own unitary state and reporting policy. All native
        implementations are unavailable; the multi-zone AHU schematic and
        operating-state classifier do not apply to this page.
      </p>
    </section>
    <AhuSchematic
      v-else
      :roles="rule.figureData.equipment.highlightRoles"
      :text-alternative="rule.figureData.equipment.textAlternative"
      :highlighted="highlighted"
    />
    <details v-if="'vpacc' in rule.pipeline" @toggle="openIllustration">
      <summary>
        Explore a qualified LBNL fan-powered observation crop, without a VPACC
        verdict
      </summary>
      <LbnlFpuIllustration v-if="illustrationOpened" :imperial="imperial" />
    </details>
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
    <!-- eslint-disable vue/no-v-html -->
    <div
      class="table-scroll"
      tabindex="0"
      role="region"
      aria-label="Fault equation"
      v-html="rule.mathHtml"
    />
    <!-- eslint-enable vue/no-v-html -->
    <details>
      <summary>Copyable LaTeX</summary>
      <code>{{ rule.math.latex }}</code>
    </details>
    <h2>Logic</h2>
    <template v-if="rule.logic.kind === 'procedural'">
      <p v-if="rule.sourceProfile">
        This source condition is an explicitly numbered procedure. It has no
        substitute Boolean or CDL expression.
      </p>
      <p v-else>
        This VPACC condition is an explicitly specified procedure. It has no
        substitute Boolean or CDL expression.
      </p>
      <ol class="source-procedure">
        <li v-for="(step, index) in rule.logic.steps" :key="index">
          {{ step }}
        </li>
      </ol>
      <p>{{ rule.logic.cdlReason }}</p>
    </template>
    <template v-else>
      <p v-if="rule.sourceProfile">
        Expression labels refer to the source-wire bindings above. Assessment
        follows the separate source-profile timing and numeric contract.
      </p>
      <p v-else-if="'unitary' in rule.pipeline">
        These are read-only unitary expression labels. Independent measurement
        banks, current operands, structural branches and alarm-only suppression
        follow the separately reviewed unitary policy. No browser fault math or
        native evaluation is available.
      </p>
      <p v-else>
        Read each operator as a combination of its input nodes. Temporal stages
        apply before confirmation.
      </p>
      <LogicDiagram
        :purpose="rule.sourceProfile ? 'source' : undefined"
        :graph="rule.figureData.logic.graph"
      />
    </template>
    <InputEligibility
      v-if="rule.figureData.logic.eligibility"
      :graph="rule.figureData.logic.eligibility.graph"
      :math-html="rule.eligibilityMathHtml || ''"
      :policy="'apar' in rule.pipeline ? 'apar' : 'canonical'"
    />
    <div
      class="table-scroll"
      tabindex="0"
      role="region"
      aria-label="Symbols and quantities"
    >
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
            @mouseenter="
              highlighted =
                symbol.role ||
                symbol.parameter ||
                symbol.sourceOperand ||
                symbol.aparOperand ||
                ''
            "
            @mouseleave="highlighted = ''"
            @focus="
              highlighted =
                symbol.role ||
                symbol.parameter ||
                symbol.sourceOperand ||
                symbol.aparOperand ||
                ''
            "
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
    <template v-if="rule.sourceProfile">
      <p>
        This source profile counts forward-held row durations and can label a
        row retrospectively after its completed hold. FC4 additionally uses
        completed UTC clock-hour destination counts. Source CASE outcomes,
        row-window readiness and source summary suppression differ from the
        canonical profile.
      </p>
      <p>
        Exact source summary decimals and nulls are preserved in downloadable
        expected files. Common SI counters use the profile's separate documented
        assessment; covered time can exceed active time in this source profile.
      </p>
      <figure>
        <figcaption>Authored source-profile timing witness</figcaption>
        <p>
          {{
            (rule.figureData.timing as { textAlternative?: string })
              ?.textAlternative
          }}
        </p>
        <details>
          <summary>Literal timing figure data</summary>
          <pre>{{ JSON.stringify(rule.figureData.timing, null, 2) }}</pre>
        </details>
      </figure>
    </template>
    <template v-else-if="'apar' in rule.pipeline">
      <p>
        This APAR table policy starts occupied and mode clocks concurrently and
        normalizes commands before role-local EWMA. Defaults first assess a
        stable initial mode at 90 minutes and confirm continuous true at 150
        minutes. Rule 28 instead requires occupied delay and a full known
        rolling hour. Only exact 60-second links contribute duration. Native
        examples use their explicit qualified APAR hardware and context binding.
      </p>
      <p>
        {{
          (rule.figureData.timing as { textAlternative?: string })
            ?.textAlternative
        }}
      </p>
    </template>
    <template v-else-if="'vpacc' in rule.pipeline">
      <p>
        This separate VPACC policy uses explicit occupied truth, a fixed
        supplied 60-second grid and a first occupied hour without assessment.
        Raw equals confirmed; there is no G36 fan proof, test mode or
        confirmation delay. Missing channel values reset only that channel.
        Unoccupied, unknown occupancy and gaps reset the occupied clock and all
        sums.
      </p>
      <p>
        Commissioned mean, positive standard deviation, slack and strict limits
        are required explicit bindings, not universal card defaults.
        <a href="#learn/cusum">Inspect the frozen hand CUSUM lesson</a>.
      </p>
    </template>
    <p v-else-if="'unitary' in rule.pipeline">
      Independent evidence banks and unsuppressed confirmation follow the
      unitary policy. Alarm suppression preserves raw evidence and the actual
      streak but gates public coverage. Counter conditions require a complete
      known hour; missing grid steps exclude the gap and restart history. These
      are reviewed hand timing controls, with no native evaluator available.
    </p>
    <p v-else>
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
    <div
      class="table-scroll"
      tabindex="0"
      role="region"
      aria-label="Parameter defaults and bounds"
    >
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
              <span v-if="parameter.default === null"
                >Commissioning required</span
              >
              <UnitValue
                v-else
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
      <ImplementationCode :rule="rule" :language="language" />
    </section>
    <h2>
      {{
        rule.unitaryVectors
          ? "Hand vectors (native unavailable)"
          : "Golden vectors"
      }}
    </h2>
    <ul>
      <li
        v-for="item in rule.unitaryVectors || rule.vectors"
        :key="item.case.id"
      >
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
