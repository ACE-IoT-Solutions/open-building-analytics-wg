<script setup lang="ts">
import { computed, onUnmounted, ref, shallowRef, watch } from "vue";
import { loadRule, type Rule } from "../lib/content";
import { Engine, type RuleOutput } from "../lib/runtime";
import { sampleStories } from "../lib/samples/catalog";
import {
  displayNumber,
  displayUnit,
  flagLabel,
  reading,
} from "../lib/samples/geometry";
import SampleTrace from "./SampleTrace.vue";
const props = defineProps<{ sampleId: string; imperial: boolean }>();
const story = computed(
  () => sampleStories.find((s) => s.id === props.sampleId) ?? sampleStories[0],
);
const rule = shallowRef<Rule>();
const result = shallowRef<RuleOutput>();
const selected = ref(0),
  error = ref("");
let engine: Engine | undefined;
let revision = 0;
const vector = computed(() =>
  rule.value?.vectors.find((v) => v.case.id === story.value.caseId),
);
const params = computed<Record<string, number>>(() => ({
  ...Object.fromEntries(
    (rule.value?.parameters ?? []).map((p) => [p.name, p.default]),
  ),
  ...vector.value?.case.params,
}));
const rows = computed(() => vector.value?.input ?? []);
const quantities = computed(() =>
  story.value.panels.flatMap((p) =>
    p.series.map((s) => ({ ...s, unit: p.unit })),
  ),
);
const status = computed(
  () =>
    ({
      fault: "Confirmed fault",
      pass: "No confirmed fault",
      not_applicable: "Not applicable",
      not_assessed: "Not assessed",
    })[result.value?.summary.status ?? ""] ??
    result.value?.summary.status.replaceAll("_", " "),
);
const nativeCase = computed(() => ({
  rawFlag: flagLabel(result.value?.raw[selected.value]),
  confirmedFlag: flagLabel(result.value?.confirmed[selected.value]),
}));
function formatted(role: string, unit: string, index = selected.value) {
  const value = reading(rows.value[index]?.[role]);
  return Number.isFinite(value)
    ? `${Number(displayNumber(value, unit, props.imperial).toFixed(unit === "Pa" && props.imperial ? 3 : 2))} ${displayUnit(unit, props.imperial) === "1" ? "" : displayUnit(unit, props.imperial)}`.trim()
    : "Missing";
}
watch(
  story,
  async (currentStory) => {
    const current = ++revision;
    result.value = undefined;
    rule.value = undefined;
    error.value = "";
    selected.value = 0;
    try {
      const loaded = await loadRule(currentStory.ruleId);
      if (revision !== current) return;
      rule.value = loaded;
      const source = loaded.vectors.find(
        (v) => v.case.id === currentStory.caseId,
      );
      if (!source?.input.length)
        throw new Error("The selected reference vector is unavailable.");
      engine ??= new Engine();
      const output = await engine.run(
        loaded.id,
        {
          timestamps: Float64Array.from(
            source.input,
            (row) => Date.parse(row.timestamp_utc) / 1000,
          ),
          columns: Object.fromEntries(
            loaded.roles.required.map((role) => [
              role.name,
              Float64Array.from(source.input, (row) => reading(row[role.name])),
            ]),
          ),
        },
        params.value,
      );
      if (revision !== current) return;
      result.value = output;
      selected.value =
        currentStory.initialSample ??
        Math.max(
          0,
          output.confirmed.findIndex((value) => value === 1),
        );
    } catch (failure) {
      if (revision === current) error.value = String(failure);
    }
  },
  { immediate: true },
);
onUnmounted(() => {
  revision++;
  engine?.close();
});
</script>
<template>
  <section class="sample-lab" aria-labelledby="sample-lab-title">
    <div class="lab-intro">
      <div>
        <p class="eyebrow">The sample lab / first collection</p>
        <h1 id="sample-lab-title">
          See the signal.<br /><span>Understand the fault.</span>
        </h1>
        <p class="lead">
          Ten small reference histories. Follow the measurements, inspect the
          timing, and see what the rule actually flags.
        </p>
      </div>
      <div class="lab-index">
        <strong>10</strong><span>curated samples<br />5 reference rules</span
        ><a href="#rules">Explore the full library ↗</a>
      </div>
    </div>
    <div class="lab-workspace">
      <nav class="sample-picker" aria-label="Reference samples">
        <div class="picker-heading">
          <span>Choose a story</span><span>01—10</span>
        </div>
        <a
          v-for="(item, index) in sampleStories"
          :key="item.id"
          :href="`#samples/${item.id}`"
          :aria-current="item.id === story.id ? 'page' : undefined"
          class="sample-choice"
        >
          <span class="sample-number">{{
            String(index + 1).padStart(2, "0")
          }}</span><span
            ><small>{{ item.topic }}</small
            ><strong>{{ item.title }}</strong></span
          ><span class="sample-arrow" aria-hidden="true">↗</span>
        </a>
      </nav>
      <div class="sample-stage">
        <div class="sample-heading">
          <div>
            <p class="eyebrow">
              {{ story.topic }} <span> / {{ story.ruleId }}</span>
            </p>
            <h2>{{ story.title }}</h2>
          </div>
          <a class="quiet-link" :href="`#rules/${story.ruleId}`"
            >Read the rule ↗</a
          >
        </div>
        <p class="sample-description">{{ story.description }}</p>
        <p v-if="error" role="alert" class="notice">{{ error }}</p>
        <p v-else-if="!result" role="status" class="sample-loading">
          Loading the reference and evaluating it locally…
        </p>
        <template v-else-if="vector && rule">
          <div class="sample-verdict" role="status">
            <span
              class="verdict-label"
              :class="{
                'is-flagged': result.summary.status === 'fault',
                'is-unassessed': ['not_applicable', 'not_assessed'].includes(
                  result.summary.status,
                ),
              }"
              ><i aria-hidden="true" />{{ status }}</span
            ><span
              >{{ result.summary.faultSeconds }} s confirmed ·
              {{ rows.length }} observations</span
            ><span class="local-compute">Evaluated locally · Rust/WASM</span>
          </div>
          <div class="sample-chart-layout">
            <div class="sample-chart-main">
              <SampleTrace
                :rows="rows"
                :panels="story.panels"
                :result="result"
                :selected="selected"
                :max-gap="params.maxGapSeconds"
                :imperial="imperial"
                @inspect="selected = $event"
              />
              <div class="sample-inspection-control">
                <label for="lab-sample"
                  >Inspect observation
                  <strong>{{ selected + 1 }} / {{ rows.length }}</strong></label
                ><input
                  id="lab-sample"
                  v-model.number="selected"
                  type="range"
                  min="0"
                  :max="rows.length - 1"
                  :aria-valuetext="`${rows[selected]?.timestamp_utc}; raw ${nativeCase.rawFlag}; confirmed ${nativeCase.confirmedFlag}`"
                />
              </div>
            </div>
            <aside class="sample-inspector" aria-label="Selected observation">
              <p class="eyebrow">At the cursor</p>
              <time :datetime="rows[selected]?.timestamp_utc"
                >{{ rows[selected]?.timestamp_utc.slice(11, 19) }}
                <small>UTC</small></time
              >
              <dl>
                <template v-for="quantity in quantities" :key="quantity.role"
                  ><dt>{{ quantity.label }}</dt>
                  <dd
                    :class="{
                      'missing-value':
                        formatted(quantity.role, quantity.unit) === 'Missing',
                    }"
                  >
                    {{ formatted(quantity.role, quantity.unit) }}
                  </dd></template
                >
              </dl>
              <div class="inspector-flags">
                <p>
                  <span>Raw condition</span
                  ><strong>{{ nativeCase.rawFlag }}</strong>
                </p>
                <p>
                  <span>Confirmed</span
                  ><strong>{{ nativeCase.confirmedFlag }}</strong>
                </p>
              </div>
            </aside>
          </div>
          <aside class="reading-note">
            <span aria-hidden="true">↳</span>
            <div>
              <h3>What to notice</h3>
              <p>{{ story.notice }}</p>
            </div>
          </aside>
          <details class="sample-evidence">
            <summary>Inspect the source data & example settings</summary>
            <p>
              Original reference vector <code>{{ story.caseId }}</code> for
              <code>{{ story.ruleId }}</code>. These are teaching vectors, not a
              building's operational history. Geometry uses the original clock
              and measurements; all flags and timing come from the native
              worker.
            </p>
            <div class="sample-evidence-links">
              <a
                :href="`./vectors/${story.ruleId}/${story.caseId}/input.csv`"
                download
                >Download input CSV ↗</a
              ><a
                :href="`./vectors/${story.ruleId}/${story.caseId}/expected.json`"
                download
                >Independent expected result ↗</a
              >
            </div>
            <p class="sample-settings">
              <span v-for="(value, name) in params" :key="name"
                ><code>{{ name }}</code> {{ value }}</span
              >
            </p>
            <div class="table-scroll">
              <table>
                <caption>
                  Original observations and native sample flags. Display units
                  follow your preference.
                </caption>
                <thead>
                  <tr>
                    <th scope="col">UTC</th>
                    <th
                      v-for="quantity in quantities"
                      :key="quantity.role"
                      scope="col"
                    >
                      {{ quantity.label }}
                    </th>
                    <th scope="col">Raw</th>
                    <th scope="col">Confirmed</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="(row, i) in rows" :key="row.timestamp_utc">
                    <th scope="row">{{ row.timestamp_utc }}</th>
                    <td v-for="quantity in quantities" :key="quantity.role">
                      {{ formatted(quantity.role, quantity.unit, i) }}
                    </td>
                    <td>{{ flagLabel(result.raw[i]) }}</td>
                    <td>{{ flagLabel(result.confirmed[i]) }}</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </details>
        </template>
      </div>
    </div>
    <p class="lab-footnote">
      Educational reference screening. A flag is a question to investigate, not
      a diagnosis or a commissioned control sequence. Equations, source limits,
      and the rest of the catalog remain on the rule pages.
    </p>
  </section>
</template>
