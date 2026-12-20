<script setup lang="ts">
import { computed, defineAsyncComponent, ref, watch } from "vue";
import { loadRule, type Rule } from "../lib/content";
import RuleStatusBadge from "./RuleStatusBadge.vue";
import RuleMeasurementContext from "./RuleMeasurementContext.vue";
import SourceBasisBadge from "./SourceBasisBadge.vue";
import RuleParameters from "./RuleParameters.vue";
import InteractiveExample from "./InteractiveExample.vue";
import LogicDiagram from "./LogicDiagram.vue";
import EconomizerWorkspace from "./EconomizerWorkspace.vue";
import ScheduleRuntimeWorkspace from "./ScheduleRuntimeWorkspace.vue";
import UnitaryFCUWorkspace from "./UnitaryFCUWorkspace.vue";
import UnitarySZVAVWorkspace from "./UnitarySZVAVWorkspace.vue";
import AircxInteractive from "./AircxInteractive.vue";
import AircxExamples from "./AircxExamples.vue";
import VpaccWorkspace from "./VpaccWorkspace.vue";
import RuleTimingPolicy from "./RuleTimingPolicy.vue";
import InputEligibility from "./InputEligibility.vue";
import LanguageTabs from "./LanguageTabs.vue";
import ImplementationCode from "./ImplementationCode.vue";
import RuleVectors from "./RuleVectors.vue";
import RuleVariants from "./RuleVariants.vue";
import ResetTrimWorkspace from "./ResetTrimWorkspace.vue";
import MinimumOAWorkspace from "./MinimumOAWorkspace.vue";
import ChilledWaterWorkspace from "./ChilledWaterWorkspace.vue";
import CondenserWaterExamples from "./CondenserWaterExamples.vue";
import ZoneComfortTeaching from "./ZoneComfortTeaching.vue";
import TerminalSetbackTeaching from "./TerminalSetbackTeaching.vue";
import { sampleForRule } from "../lib/samples/catalog";
import sources from "../data/generated/sources.json";
import matrix from "../../public/conformance.json";
import OperatingStates from "./OperatingStates.vue";
const LbnlIllustration = defineAsyncComponent(
  () => import("./LbnlIllustration.vue"),
);
const LbnlFpuIllustration = defineAsyncComponent(
  () => import("./LbnlFpuIllustration.vue"),
);
const illustrationOpened = ref(false);
const szvavProfileSelected = ref(false);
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
    szvavProfileSelected.value = false;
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
    <UnitarySZVAVWorkspace
      v-if="rule.family === 'g36.szvav'"
      :key="rule.id"
      :rule="rule"
      :selected="szvavProfileSelected"
      @select="szvavProfileSelected = $event"
    />
    <template v-if="!szvavProfileSelected">
      <p v-if="sampleForRule(rule.id)" class="rule-sample-link">
        <a :href="`#samples/${sampleForRule(rule.id)!.id}`"
          >Explore this rule as a time series ↗</a
        >
      </p>
      <h2>What it detects</h2>
      <p>{{ rule.summary }}</p>
      <h3>Why it matters</h3>
      <p>{{ rule.whyItMatters }}</p>
      <h2>When to assess</h2>
      <p>{{ rule.applicability.limitations }}</p>
      <p>
        {{
          "utilitySIAggregate" in rule.pipeline
            ? "Input contract"
            : "vpacc" in rule.pipeline
              ? "Eligibility"
              : "Run proof"
        }}:
        {{ rule.applicability.requiredGates.join(", ") }}
      </p>
      <details v-if="rule.family === 'g36.mzvav'">
        <summary>See this condition in the operating-state system</summary>
        <OperatingStates :rule-id="rule.id" />
      </details>
      <h2>Measurements in context</h2>
      <RuleMeasurementContext :rule="rule" :highlighted="highlighted" />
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
        <p v-else-if="'zoneComfort' in rule.pipeline">
          This canonical named proposal preserves complete typed19, conditional
          occupancy, direct ratio/temperature/seconds predicates and explicit
          display-only signal projections. Default and browser availability
          remain separate.
        </p>
        <p v-else-if="'condenserWaterPrimary' in rule.pipeline">
          This condenser-water procedure preserves its own source proof,
          eligibility and sample outputs. It does not use canonical AHU
          operating states.
        </p>
        <p v-else-if="'chilledWaterLowDelta' in rule.pipeline">
          This profile returns aggregates without sample states. History and
          bound series use separate adapters; availability appears below.
        </p>
        <p v-else-if="'utilitySIAggregate' in rule.pipeline">
          This distinct SI aggregate profile has complete typed Level1 outcomes.
          It defines no raw/confirmed series, measured duration or healthy
          state. The PG-backed wrapper is not native Python arithmetic.
        </p>
        <p v-else-if="'minimumOutdoorAir' in rule.pipeline">
          This outdoor-air procedure produces one exact source aggregate. Its
          separate Level 1 profile retains complete aggregate and refusal
          envelopes.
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
          These read-only expression labels describe the unitary teaching
          contract. Independent measurement banks, current operands, structural
          branches and alarm-only suppression follow its reviewed policy.
          Available native examples use the separately selected profile and its
          own contract; their availability does not make these labels
          executable.
        </p>
        <p v-else>
          Read each operator as a combination of its input nodes. Temporal
          stages apply before confirmation.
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
      <MinimumOAWorkspace
        v-if="'minimumOutdoorAir' in rule.pipeline"
        :key="rule.id"
        :rule="rule"
      />
      <ChilledWaterWorkspace
        v-if="'chilledWaterLowDelta' in rule.pipeline"
        :key="rule.id"
        :rule="rule"
      />
      <CondenserWaterExamples
        v-if="'condenserWaterPrimary' in rule.pipeline"
        :rule="rule"
      />
      <ScheduleRuntimeWorkspace
        v-if="'scheduleRuntime' in rule.pipeline"
        :key="rule.id"
        :rule="rule"
      />
      <UnitaryFCUWorkspace
        v-if="rule.family === 'g36.fcu'"
        :key="rule.id"
        :rule="rule"
      />
      <AircxExamples v-if="rule.aircxPresentation" :rule="rule" />
      <InteractiveExample
        v-if="
          !('economizerScreening' in rule.pipeline) &&
          !('resetTrim' in rule.pipeline) &&
          !('scheduleRuntime' in rule.pipeline) &&
          !('minimumOutdoorAir' in rule.pipeline) &&
          !('chilledWaterLowDelta' in rule.pipeline) &&
          !('condenserWaterPrimary' in rule.pipeline) &&
          !('utilitySIAggregate' in rule.pipeline) &&
          !('terminalSetback' in rule.pipeline) &&
          rule.family !== 'g36.fcu' &&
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
          !('minimumOutdoorAir' in rule.pipeline) &&
          !('chilledWaterLowDelta' in rule.pipeline) &&
          !('condenserWaterPrimary' in rule.pipeline) &&
          !('utilitySIAggregate' in rule.pipeline) &&
          !('terminalSetback' in rule.pipeline) &&
          rule.family !== 'g36.fcu' &&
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
      <TerminalSetbackTeaching
        v-if="rule.terminalSetbackPresentation"
        :presentation="rule.terminalSetbackPresentation"
      />
      <ZoneComfortTeaching
        v-else-if="rule.zoneComfortPresentation"
        :presentation="rule.zoneComfortPresentation"
      />
      <RuleParameters
        v-else
        :rule="rule"
        :imperial="imperial"
        :highlighted="highlighted"
      />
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
      <RuleVariants :rule-id="rule.id" :variants="rule.variants" />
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
    </template>
    <p>{{ rule.licenceNote }}</p>
  </article>
  <p v-else role="status">Loading rule…</p>
</template>
