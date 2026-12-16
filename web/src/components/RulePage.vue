<script setup lang="ts">
import { computed, defineAsyncComponent, ref, watch } from "vue";
import { loadRule, type Rule } from "../lib/content";
import RuleStatusBadge from "./RuleStatusBadge.vue";
import SourceBasisBadge from "./SourceBasisBadge.vue";
import UnitValue from "./UnitValue.vue";
import InteractiveExample from "./InteractiveExample.vue";
import AhuSchematic from "./AhuSchematic.vue";
import LogicDiagram from "./LogicDiagram.vue";
import EconomizerWorkspace from "./EconomizerWorkspace.vue";
import EconomizerFigures from "./EconomizerFigures.vue";
import UnitaryFigures from "./UnitaryFigures.vue";
import SourceProfileDetails from "./SourceProfileDetails.vue";
import AircxDefinition from "./AircxDefinition.vue";
import ScheduleRuntimeDefinition from "./ScheduleRuntimeDefinition.vue";
import ScheduleRuntimeWorkspace from "./ScheduleRuntimeWorkspace.vue";
import AircxInteractive from "./AircxInteractive.vue";
import AircxExamples from "./AircxExamples.vue";
import VpaccWorkspace from "./VpaccWorkspace.vue";
import VpaccDefinition from "./VpaccDefinition.vue";
import SourceScreeningDetails from "./SourceScreeningDetails.vue";
import RuleTimingPolicy from "./RuleTimingPolicy.vue";
import InputEligibility from "./InputEligibility.vue";
import LanguageTabs from "./LanguageTabs.vue";
import ImplementationCode from "./ImplementationCode.vue";
import RuleVectors from "./RuleVectors.vue";
import ResetTrimWorkspace from "./ResetTrimWorkspace.vue";
import ResetTrimDefinition from "./ResetTrimDefinition.vue";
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
    <AircxDefinition v-if="rule.aircxPresentation" :rule="rule" />
    <ScheduleRuntimeDefinition
      v-else-if="'scheduleRuntime' in rule.pipeline"
      :rule="rule"
    />
    <SourceProfileDetails
      v-else-if="rule.sourceProfile"
      :rule="rule"
      :profile="rule.sourceProfile"
      :highlighted="highlighted"
    />
    <SourceScreeningDetails
      v-else-if="'sourceScreening' in rule.pipeline"
      :rule="rule"
    />
    <section
      v-else-if="'economizerScreening' in rule.pipeline"
      aria-label="Economizer source context"
    >
      <p>
        These six draft screens use explicit equipment, passive weather and
        same-preheat-coil qualifications. Python and Rust provide native batch
        APIs; the implementation table records availability for each target.
      </p>
      <EconomizerFigures :figures="rule.economizerFigures || []" />
    </section>
    <ResetTrimDefinition
      v-else-if="'resetTrim' in rule.pipeline"
      :rule="rule"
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
      <p
        v-else-if="
          'sourceScreening' in rule.pipeline ||
          'economizerScreening' in rule.pipeline ||
          'resetTrim' in rule.pipeline ||
          'scheduleRuntime' in rule.pipeline
        "
      >
        This draft preserves the literal SQL comparison and numbered screening
        procedure. It does not substitute a canonical or browser evaluator.
      </p>
      <p v-else-if="rule.aircxPresentation">
        This completed-window condition is a fixed procedure over qualified
        cohorts, collectors and local dates. Read-only labels describe stored
        evidence; they are not an executable Boolean or browser evaluator.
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
      <LogicDiagram
        v-if="rule.aircxPresentation"
        :graph="rule.figureData.logic.graph"
        :viewer-id="`${rule.id}-collector-policy`"
        viewer-label="Completed-window collector policy diagram"
      />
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
      v-if="rule.figureData.logic?.eligibility"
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
    <RuleTimingPolicy :rule="rule" />
    <AircxInteractive
      v-if="
        rule.aircxPresentation &&
        rule.implementations.rust.status !== 'not_implemented' &&
        rule.implementations.rust.path
      "
      :key="rule.id"
      :rule="rule"
    />
    <EconomizerWorkspace
      v-if="'economizerScreening' in rule.pipeline"
      :key="rule.id"
      :rule="rule"
    />
    <VpaccWorkspace
      v-if="
        'vpacc' in rule.pipeline &&
        rule.implementations.rust.status !== 'not_implemented' &&
        rule.implementations.rust.path
      "
      :key="rule.id"
      :rule="rule"
    />
    <ResetTrimWorkspace
      v-if="'resetTrim' in rule.pipeline"
      :key="rule.id"
      :rule="rule"
    />
    <ScheduleRuntimeWorkspace
      v-if="'scheduleRuntime' in rule.pipeline"
      :key="rule.id"
      :rule="rule"
    />
    <AircxExamples v-if="rule.aircxPresentation" :rule="rule" />
    <InteractiveExample
      v-if="
        !('economizerScreening' in rule.pipeline) &&
        !('resetTrim' in rule.pipeline) &&
        !('scheduleRuntime' in rule.pipeline) &&
        !('vpacc' in rule.pipeline) &&
        rule.vectors.length &&
        rule.implementations.rust.path &&
        rule.implementations.rust.status !== 'not_implemented'
      "
      :rule="rule"
      :imperial="imperial"
    />
    <p
      v-else-if="
        !('economizerScreening' in rule.pipeline) &&
        !('resetTrim' in rule.pipeline) &&
        !('scheduleRuntime' in rule.pipeline) &&
        !(
          'vpacc' in rule.pipeline &&
          rule.implementations.rust.status !== 'not_implemented' &&
          rule.implementations.rust.path
        )
      "
    >
      Interactive evaluation awaits a native Rust implementation. The worked
      vectors and available language implementations remain available below.
    </p>
    <h2>Parameters</h2>
    <p v-if="'resetTrim' in rule.pipeline">
      This source profile retains declared tuner units, including confirm_min
      minutes and RESET slope percent. Poll cadence is a separate request field;
      display units do not change the raw request.
    </p>
    <p v-else>
      Display units can change. Evaluation always uses canonical SI values.
    </p>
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
    <RuleVectors :rule="rule" />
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
