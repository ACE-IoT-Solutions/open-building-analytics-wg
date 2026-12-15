<script setup lang="ts">
import type { UnwrapNestedRefs } from "vue";
import SourceScreeningSummary from "./SourceScreeningSummary.vue";
import SourceExecutionView from "./SourceExecutionView.vue";
import type { usePlayground } from "../lib/playground/session";
const emit = defineEmits<{ job: [id: string]; role: [name: string] }>();
defineProps<{ session: UnwrapNestedRefs<ReturnType<typeof usePlayground>> }>();
</script>
<template>
  <section aria-labelledby="playground-results-heading">
    <h2 id="playground-results-heading">Screening results</h2>
    <p>
      {{ session.evaluation!.rowCount.toLocaleString() }} complete observations
      per job; native evaluation and SI binding took
      {{ session.evaluation!.milliseconds.toFixed(1) }} ms in the worker.
      Full-resolution evaluation and CSV exports are retained in memory.
    </p>
    <div
      class="table-scroll"
      role="region"
      aria-label="Per-rule results"
      tabindex="0"
    >
      <table>
        <thead>
          <tr>
            <th scope="col">Configuration</th>
            <th scope="col">Native status</th>
            <th scope="col">Fault hours</th>
            <th scope="col">Covered hours</th>
            <th scope="col">Active hours</th>
            <th scope="col">Reason</th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="(result, index) in session.evaluation!.results"
            :key="result.id"
          >
            <th scope="row">{{ index + 1 }}: {{ result.ruleId }}</th>
            <td>{{ result.summary.status }}</td>
            <td>{{ (result.summary.faultSeconds / 3600).toFixed(4) }}</td>
            <td>{{ (result.summary.coveredSeconds / 3600).toFixed(4) }}</td>
            <td>{{ (result.summary.activeSeconds / 3600).toFixed(4) }}</td>
            <td>{{ result.summary.reason || "—" }}</td>
          </tr>
        </tbody>
      </table>
    </div>
    <label
      >Result configuration
      <select
        :value="session.selected"
        :disabled="session.busy"
        @change="emit('job', ($event.target as HTMLSelectElement).value)"
      >
        <option
          v-for="(result, index) in session.evaluation!.results"
          :key="result.id"
          :value="result.id"
        >
          {{ index + 1 }}: {{ result.ruleId }}
        </option>
      </select></label
    >
    <label
      >Trend measurement
      <select
        :value="session.displayRole"
        :disabled="session.busy"
        @change="emit('role', ($event.target as HTMLSelectElement).value)"
      >
        <option value="">First required role</option>
        <option
          v-for="role in session.selectedProfile?.roles"
          :key="role.name"
          :value="role.name"
        >
          {{ role.name }} ({{ role.unit }})
        </option>
      </select></label
    >
    <SourceScreeningSummary
      v-if="session.display?.screening"
      v-bind="session.display.screening"
    />
    <SourceExecutionView
      v-if="session.display?.source"
      :profile-id="session.display.source.profileId"
      :execution="session.display.source.execution"
      :summary="session.display.source.summary"
      :sample="0"
    />
    <template v-if="session.display"
      ><p>
        Rows {{ session.display.start + 1 }}–{{ session.display.end + 1 }} of
        {{ session.display.total.toLocaleString() }}. The trend is a bounded
        display window of at most 1,001 original observations with exact native
        event intervals in that window. No evaluation or export rows are
        downsampled. Gray means unknown or an uncovered gap, blue means false,
        orange means fault. For Source profiles, a false band is the source
        result, including its CASE/fallback behavior; it does not establish
        healthy equipment.
      </p>
      <figure>
        <figcaption>
          {{ session.display.role }} ({{ session.display.unit }}) · raw band
          above confirmed band
        </figcaption>
        <svg
          viewBox="0 0 800 285"
          role="img"
          :aria-label="`${session.display.role} trend, raw and confirmed native fault bands. Window begins ${session.display.times[0]} Unix UTC seconds.`"
        >
          <path :d="session.display.signal" class="signal" fill="none" />
          <path
            v-for="band in session.display.bands"
            :key="band.state"
            :d="band.path"
            :class="['band', band.state.split('-')[1]]"
          />
          <text x="5" y="205">Raw</text>
          <text x="5" y="240">Final</text>
          <text x="60" y="275">{{ session.display.times[0] }}</text>
          <text x="750" y="275" text-anchor="end">
            {{ session.display.times.at(-1) }} UTC seconds
          </text>
        </svg>
      </figure>
      <div class="actions">
        <button
          type="button"
          :disabled="session.busy || session.display.start === 0"
          @click="session.view(Math.max(0, session.display!.start - 1000))"
        >
          Previous 1,000 rows</button
        ><button
          type="button"
          :disabled="
            session.busy || session.display.end >= session.display.total - 1
          "
          @click="session.view(session.display!.end)"
        >
          Next 1,000 rows
        </button>
      </div>
      <details>
        <summary>Accessible native band descriptions</summary>
        <p>
          Fault-band colors display the worker's native raw and confirmed
          outputs; they do not classify the observations again. The full exact
          booleans and unknown cells, diagnostics and UTC timestamps are
          available in the CSV export. Native durations are shown in the results
          table.
        </p>
      </details></template
    >
    <button
      v-if="session.display?.screening"
      type="button"
      :disabled="session.busy"
      @click="session.exportEvidence"
    >
      Download qualified binding and source summary JSON
    </button>
    <button type="button" :disabled="session.busy" @click="session.exportCsv">
      Download selected full CSV results
    </button>
    <p>
      One CSV per configuration, including every original timestamp, native
      raw/confirmed result and native diagnostic. Empty result cells mean
      unknown, not healthy. Mapping JSON contains headers and declared
      bindings/parameters, never the observation rows.
    </p>
  </section>
</template>
<style scoped lang="scss">
.table-scroll {
  overflow-x: auto;
}
table {
  width: 100%;
  border-collapse: collapse;
}
th,
td {
  text-align: left;
  padding: 0.6rem;
  border: 1px solid var(--oba-border);
  white-space: nowrap;
}
label {
  display: flex;
  flex-direction: column;
  gap: 0.4rem;
  margin-block: 1rem;
}
select {
  max-width: 100%;
}
svg {
  width: 100%;
  display: block;
}
text {
  fill: var(--oba-text);
  font-size: 12px;
}
.signal {
  stroke: var(--oba-brand-cyan);
  stroke-width: 2;
}
.unknown {
  fill: var(--oba-border);
}
.fault {
  fill: var(--oba-brand-orange);
}
.pass {
  fill: var(--oba-brand-blue);
}
figure {
  margin-inline: 0;
}
.actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
  margin-block: 1rem;
}
</style>
