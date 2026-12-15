<script setup lang="ts">
import { reactive, ref } from "vue";
import { usePlayground } from "../lib/playground/session";
import { unitsFor } from "../lib/playground/units";
import PlaygroundResults from "./PlaygroundResults.vue";
const s = reactive(usePlayground());
const rule = ref(""),
  sampleId = ref(""),
  acknowledged = ref(false),
  pulses = ref(0);
function fileChange(event: Event) {
  const input = event.target as HTMLInputElement;
  if (input.files?.[0]) {
    acknowledged.value = false;
    void s.upload(input.files[0]);
  }
  input.value = "";
}
function change() {
  acknowledged.value = false;
  s.invalidate();
}
</script>
<template>
  <section class="playground" aria-labelledby="playground-heading">
    <h1 id="playground-heading">Local data playground</h1>
    <p>
      Educational screening output. Investigate findings; this is not
      commissioned control logic or a compliance assessment.
    </p>
    <p>
      Completed-window C6 conditions use a
      <a href="#families/aircx"
        >separate cohort-bound CSV workspace on each condition page</a
      >; they are not mapped onto this alarm-series batch interface.
    </p>
    <p>
      Six economizer source screens use a dedicated qualified history/weather
      workspace: <a href="#rules/openfdd.econ-1">ECON-1</a>,
      <a href="#rules/openfdd.econ-2">ECON-2</a>,
      <a href="#rules/openfdd.econ-3">ECON-3</a>,
      <a href="#rules/openfdd.econ-4">ECON-4</a>,
      <a href="#rules/openfdd.econ-5">ECON-5</a>,
      <a href="#rules/openfdd.econ-6">ECON-6</a>.
    </p>
    <aside class="privacy" aria-label="Data privacy">
      CSV data stays in this browser's memory. It is never uploaded or saved by
      this playground. Compute assets and bundled samples load before the file
      input becomes available. No network requests are needed after file
      ingress. Closing this page or choosing Clear releases this session; only
      explicit downloads save your results or mapping.
    </aside>
    <p v-if="!s.ready" role="status">
      Preparing local worker, native rules and sample assets…
    </p>
    <p v-if="s.error" role="alert">{{ s.error }}</p>
    <p role="status" aria-live="polite">
      {{
        s.busy
          ? "Working in the local worker…"
          : s.ready
            ? "Local compute assets ready."
            : ""
      }}
    </p>
    <button type="button" @click="pulses++">
      Check interface response ({{ pulses }})
    </button>
    <fieldset :disabled="!s.ready || s.busy">
      <legend>1. Load observations</legend>
      <label
        >Local UTF-8 CSV
        <input type="file" accept=".csv,text/csv" @change="fileChange"
      /></label>
      <p>
        Use one qualified equipment time series per CSV; no device grouping is
        inferred. Up to 64 MiB, 250,000 rows and 256 columns. Quoted commas,
        quotes and line breaks are supported. Blank/nonfinite/nonnumeric
        measurement cells become unknown; they are never filled or guessed.
        Duplicate headers, malformed CSV and ambiguous/nonincreasing clocks are
        rejected.
      </p>
      <label
        >Bundled dataset
        <select v-model="sampleId">
          <option value="">Choose a sample</option>
          <option
            v-for="sample in s.samples"
            :key="sample.id"
            :value="sample.id"
          >
            {{ sample.title }}
          </option>
        </select></label
      >
      <button
        type="button"
        :disabled="!sampleId"
        @click="
          acknowledged = false;
          s.sample(sampleId);
        "
      >
        Load bundled sample
      </button>
      <a href="#rules/g36.mzvav.fc13">LBNL source evidence and limits</a>
    </fieldset>
    <template v-if="s.data">
      <h2>Loaded: {{ s.data.label }}</h2>
      <p>
        {{ s.data.rowCount.toLocaleString() }} rows ·
        {{ s.data.headers.length }} columns. Preview is limited to three
        observations.
      </p>
      <p v-if="s.notice" class="notice">{{ s.notice }}</p>
      <details>
        <summary>Inspect raw headers and first rows</summary>
        <div
          class="table-scroll"
          role="region"
          aria-label="CSV preview"
          tabindex="0"
        >
          <table>
            <thead>
              <tr>
                <th v-for="header in s.data.headers" :key="header" scope="col">
                  {{ header }}
                </th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(row, index) in s.data.preview" :key="index">
                <td v-for="(value, column) in row" :key="column">
                  {{ value }}
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </details>
      <fieldset :disabled="s.busy" @change="change">
        <legend>2. Declare equipment and clock</legend>
        <label
          >Equipment type
          <select v-model="s.mapping.equipment">
            <option value="">Choose equipment</option>
            <option value="multi-zone-vav-ahu">Multi-zone VAV AHU</option>
            <option value="running-equipment">Running-equipment sensor</option>
            <option
              v-if="
                s.profiles.some((profile) =>
                  profile.equipment.includes('air-handling-unit'),
                )
              "
              value="air-handling-unit"
            >
              Air-handling unit (Source profile)
            </option>
            <option
              v-if="
                s.profiles.some((profile) =>
                  profile.equipment.includes('air-handling-unit'),
                )
              "
              value="air-handling-unit+multi-zone-vav-ahu+running-equipment"
            >
              Qualified multi-zone VAV AHU, Source AHU and attached sensors
            </option>
            <option value="multi-zone-vav-ahu+running-equipment">
              Multi-zone VAV AHU and attached running-equipment sensors
            </option>
          </select></label
        >
        <label
          >Timestamp column
          <select v-model="s.mapping.timestamp.column">
            <option value="">Choose a column</option>
            <option
              v-for="header in s.data.headers"
              :key="header"
              :value="header"
            >
              {{ header }}
            </option>
          </select></label
        >
        <label
          >Timestamp interpretation
          <select v-model="s.mapping.timestamp.format">
            <option value="iso">ISO 8601 with explicit Z or UTC offset</option>
            <option value="unix">Explicit Unix UTC seconds</option>
          </select></label
        >
        <p>
          No timezone is assigned to offset-free LBNL source clocks. Supply
          separately qualified UTC observations to assess those data. Numeric
          clocks are interpreted only when you explicitly choose Unix UTC
          seconds.
        </p>
      </fieldset>
      <fieldset :disabled="s.busy">
        <legend>3. Choose native rules and numeric parameters</legend>
        <label
          >Native rule
          <select v-model="rule">
            <option value="">Choose a rule</option>
            <option
              v-for="profile in s.profiles"
              :key="profile.id"
              :value="profile.id"
            >
              {{ profile.id }} — {{ profile.title }}
            </option>
          </select></label
        >
        <button
          type="button"
          :disabled="!rule || s.jobs.length >= 20"
          @click="
            s.add(rule);
            acknowledged = false;
          "
        >
          Add configuration
        </button>
        <p>
          {{ s.profiles.length }} distinct native rules; up to 20 configured
          jobs, including repeated rules with different parameters.
        </p>
        <details v-for="job in s.jobs" :key="job.id" class="configuration">
          <summary>
            {{ job.ruleId }} · Configuration {{ s.jobs.indexOf(job) + 1 }}
          </summary>
          <button
            type="button"
            @click="
              s.jobs = s.jobs.filter((j) => j.id !== job.id);
              change();
            "
          >
            Remove configuration {{ s.jobs.indexOf(job) + 1 }}
          </button>
          <p>
            New configurations explicitly use SI card defaults. Bundled Source
            examples preserve their authored override keyset; displayed omitted
            values remain source defaults until edited. Verify fan temperature
            rise, allowances, timing and commissioning test settings for this
            equipment; no measured fan-rise, operating state, mode history or
            run proof is inferred.
          </p>
          <div class="parameter-grid">
            <label
              v-for="parameter in s.profiles.find((p) => p.id === job.ruleId)!
                .parameters"
              :key="parameter.name"
              >{{ parameter.label }} ({{ parameter.unit }})<input
                :value="job.params[parameter.name] ?? parameter.default"
                type="number"
                step="any"
                :min="parameter.min"
                :max="parameter.max"
                @input="
                  job.params[parameter.name] = Number(
                    ($event.target as HTMLInputElement).value,
                  );
                  change();
                "
            /></label>
          </div>
          <label
            v-if="s.profiles.find((p) => p.id === job.ruleId)?.aparPolicyId"
          >
            Qualified APAR equipment and context binding (JSON)
            <textarea v-model="job.aparBindingText" rows="12" @input="change" />
            Supply the hardware identity, occupancy source, command/minimum
            bindings and derived or qualified supplied context. Mapping does not
            infer them from your CSV. Classifier tolerances must match the
            parameters.
          </label>
          <label
            v-if="
              s.profiles.find((p) => p.id === job.ruleId)?.screeningProfileId
            "
          >
            Qualified Source screening binding (JSON)
            <textarea
              v-model="job.screeningBindingText"
              rows="12"
              @input="change"
            />
            Supply equipmentId, identity sourceRoleColumns and
            resolvedProofProvenance explicitly. Map CSV columns and their units
            below. Unmapped optional operands remain null; a declared optional
            operand must be mapped to a real CSV column. No proof, aliases or
            equipment identity are inferred.
          </label>
        </details>
      </fieldset>
      <fieldset v-if="s.required.length" :disabled="s.busy" @change="change">
        <legend>4. Map qualified roles and source units</legend>
        <p>
          Choose every binding explicitly. State codes, run proof and the latest
          mode-change Unix UTC timestamp must come from qualified observations.
          Bindings are never inferred. Canonical rules do not substitute command
          for proof; Source-profile rules retain their explicitly documented
          native fallback and actuator semantics. Coil reference stations
          require the documented measurement placement.
        </p>
        <div v-for="role in s.required" :key="role.name" class="role-binding">
          <strong>{{ role.name }}</strong><span v-if="role.optional"
            >Optional source column; unbound remains unknown</span
          ><span>Native SI: {{ role.unit }}</span>
          <label
            >{{ role.name }} column
            <select v-model="s.mapping.roles[role.name].column">
              <option value="">
                {{
                  role.optional
                    ? "Unmapped — optional source evidence unknown"
                    : "Unmapped — assessment blocked"
                }}
              </option>
              <option
                v-for="header in s.data.headers"
                :key="header"
                :value="header"
              >
                {{ header }}
              </option>
            </select></label
          >
          <label
            >{{ role.name }} source unit
            <select v-model="s.mapping.roles[role.name].unit">
              <option v-for="unit in unitsFor(role)" :key="unit" :value="unit">
                {{ unit }}
              </option>
            </select></label
          >
        </div>
      </fieldset>
      <label class="acknowledgement"
        ><input v-model="acknowledged" type="checkbox" :disabled="s.busy" />I
        have checked the explicit equipment, role placement, clock, units and
        numeric parameters, including fan-rise and control timers. Missing
        observations remain unknown.</label
      >
      <div class="actions">
        <button
          type="button"
          :disabled="s.busy || !s.jobs.length || !acknowledged"
          @click="s.assess"
        >
          Run local screening</button
        ><button type="button" :disabled="s.busy" @click="s.exportMapping">
          Download mapping JSON</button
        ><button type="button" :disabled="s.busy" @click="s.clear">
          Clear local data
        </button>
      </div>
      <PlaygroundResults
        v-if="s.evaluation"
        :session="s"
        @job="
          s.selected = $event;
          s.view(0);
        "
        @role="
          s.displayRole = $event;
          s.view(s.display?.start || 0);
        "
      />
    </template>
  </section>
</template>
<style scoped lang="scss">
.playground {
  max-width: 76rem;
  overflow-wrap: anywhere;
  margin-inline: auto;
}
.privacy,
.notice {
  border: 1px solid var(--oba-border);
  padding: 1rem;
  margin-block: 1rem;
  background: var(--oba-bg-panel);
}
fieldset {
  margin-block: 1.5rem;
  padding: 1rem;
  min-width: 0;
  border: 1px solid var(--oba-border);
}
legend,
strong {
  font-weight: 700;
  overflow-wrap: anywhere;
}
label {
  display: flex;
  flex-direction: column;
  gap: 0.35rem;
  margin-block: 0.75rem;
}
select {
  width: 100%;
  box-sizing: border-box;
}
select,
input {
  max-width: 100%;
  min-width: 0;
}
.configuration {
  border-top: 1px solid var(--oba-border);
  padding-block: 0.8rem;
}
.parameter-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 18rem), 1fr));
  gap: 0 1rem;
}
.role-binding {
  padding-block: 0.75rem;
  border-bottom: 1px solid var(--oba-border);
  display: grid;
  grid-template-columns: minmax(0, 1fr);
}
.role-binding span {
  display: block;
}
.actions {
  display: flex;
  gap: 0.75rem;
  flex-wrap: wrap;
  margin-block: 1rem;
}
.acknowledgement {
  display: block;
}
.table-scroll {
  overflow-x: auto;
}
table {
  border-collapse: collapse;
}
th,
td {
  padding: 0.5rem;
  border: 1px solid var(--oba-border);
  white-space: nowrap;
}
</style>
