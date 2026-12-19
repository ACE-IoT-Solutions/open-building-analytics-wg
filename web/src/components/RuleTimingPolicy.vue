<script setup lang="ts">
import type { Rule } from "../lib/content";
import LogicDiagram from "./LogicDiagram.vue";
import SourceScreeningTiming from "./SourceScreeningTiming.vue";
defineProps<{ rule: Rule }>();
</script>
<template>
  <p v-if="rule.terminalSetbackPresentation">
    This retrospective Source batch includes each positive forward hold through
    one hour before its confirmation test. Longer gaps reset the following
    streak; the last row contributes zero time. Default confirmation is 900
    seconds; a separate explicit five-minute override is 300 seconds. The
    displayed timestamps describe a completed batch.
  </p>
  <p v-else-if="'zoneComfort' in rule.pipeline">
    This completed batch includes the current forward hold before testing
    confirmation, so row labels are retrospective. Positive holds through one
    hour count; longer gaps break confirmation and the final row holds zero.
    Unknown semantic values and conditional occupancy retain their own
    evidence/status meanings; no browser timing calculation is performed.
  </p>
  <p v-else-if="'condenserWaterPrimary' in rule.pipeline">
    Source eligibility, explicit proof and forward-held samples follow the
    numbered procedure above. Read the stored traces for each hand case. This
    page performs no timing calculation or equipment-state inference.
  </p>
  <template v-else-if="'chilledWaterLowDelta' in rule.pipeline">
    <p>
      Startup counts consecutive proven-on rows, including an explicitly
      declared resolved-proof fallback. The fixed 900-second safeguard and
      declared cadence determine a row count rather than observed elapsed time.
      Positive forward holds through one hour contribute coverage; longer gaps
      hold zero and break confirmation. Confirmation includes the current hold
      before its threshold test, and the final observation has no forward hold.
      Aggregate coverage is not a sensor completeness or health verdict.
    </p>
    <template
      v-for="figure in rule.chilledWaterPresentation?.figures"
      :key="figure.kind"
    >
      <h3>{{ figure.title }}</h3>
      <p>{{ figure.alt }}</p>
      <LogicDiagram
        :graph="figure.graph"
        :viewer-id="`${rule.id}-${figure.kind}`"
        :viewer-label="`Chilled-water ${figure.kind} diagram`"
      />
    </template>
  </template>
  <template v-else-if="'scheduleRuntime' in rule.pipeline">
    <p>
      Original UTC timestamp strings and native held/counting/confirmation
      traces define this completed batch. No browser clock conversion or timing
      evaluation occurs.
    </p>
  </template>
  <template v-else-if="rule.aircxPresentation">
    <p>
      These are completed-window and local-date outcomes. Air ordinary
      collectors inspect the old bank before appending; hot-water and economizer
      collectors append first. Their separate readiness, count, maximum-span and
      sensor qualification policies are part of the condition definition. An
      unfinished final date stays pending; EOF never manufactures a midnight
      assessment.
    </p>
    <details>
      <summary>
        Literal hand timing bounds and actual emission observations
      </summary>
      <pre tabindex="0" role="region" aria-label="Literal timing JSON">{{
        JSON.stringify(rule.figureData.timing, null, 2)
      }}</pre>
    </details>
  </template>
  <template v-else-if="rule.sourceProfile">
    <p>
      This source profile counts forward-held row durations and can label a row
      retrospectively after its completed hold. FC4 additionally uses completed
      UTC clock-hour destination counts. Source CASE outcomes, row-window
      readiness and source summary suppression differ from the canonical
      profile.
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
        <pre tabindex="0" role="region" aria-label="Literal timing JSON">{{
          JSON.stringify(rule.figureData.timing, null, 2)
        }}</pre>
      </details>
    </figure>
  </template>
  <SourceScreeningTiming
    v-else-if="'sourceScreening' in rule.pipeline"
    :rule="rule"
  />
  <template v-else-if="'economizerScreening' in rule.pipeline">
    <p>
      Completed forward holds label rows retrospectively. The last hold is zero;
      gaps over one hour contribute zero and break confirmation. Five conditions
      use a current-inclusive startup row bank from the fixed 600-second
      constant and declared poll cadence. ECON-2 has no own-fan or startup
      stage.
    </p>
    <p>
      Exact source summaries retain nullable PostgreSQL decimal text. Common SI
      seconds come directly from suppressed held totals before hours division;
      covered time does not measure sensor completeness. Arithmetic overflow
      refuses the whole batch as source_execution_error with SQLSTATE22003.
      There is no timeline or immediate streaming completion.
    </p>
  </template>
  <template v-else-if="'resetTrim' in rule.pipeline"
    ><p>
      Native equipment partitions sort exact UTC microseconds and preserve
      original response order. Positive next intervals up to 3600 seconds hold;
      longer gaps and endpoints hold zero. Confirmation includes the current
      hold against confirm_min minutes, with no backfill or invented endpoint.
      Exact nullable source NUMERIC strings remain distinct from trace seconds.
    </p></template
  >
  <template v-else-if="'apar' in rule.pipeline">
    <p>
      This APAR table policy starts occupied and mode clocks concurrently and
      normalizes commands before role-local EWMA. Defaults first assess a stable
      initial mode at 90 minutes and confirm continuous true at 150 minutes.
      Rule 28 instead requires occupied delay and a full known rolling hour.
      Only exact 60-second links contribute duration. Native examples use their
      explicit qualified APAR hardware and context binding.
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
      This separate VPACC policy uses explicit occupied truth, a fixed supplied
      60-second grid and a first occupied hour without assessment. Raw equals
      confirmed; there is no G36 fan proof, test mode or confirmation delay.
      Missing channel values reset only that channel. Unoccupied, unknown
      occupancy and gaps reset the occupied clock and all sums.
    </p>
    <p>
      Commissioned mean, positive standard deviation, slack and strict limits
      are required explicit bindings, not universal card defaults.
      <a href="#learn/cusum">Inspect the frozen hand CUSUM lesson</a>.
    </p>
  </template>
  <p v-else-if="'unitary' in rule.pipeline">
    Independent evidence banks and unsuppressed confirmation follow the unitary
    policy. Alarm suppression preserves raw evidence and the actual streak but
    gates public coverage. Counter conditions require a complete known hour;
    missing grid steps exclude the gap and restart history. These are reviewed
    hand timing controls, with no native evaluator available.
  </p>
  <p v-else>
    Unknown intervals are unassessed. Confirmation begins after the required
    elapsed duration; it does not add fault time retroactively.
  </p>
</template>
