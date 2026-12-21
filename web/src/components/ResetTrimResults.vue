<script setup lang="ts">
import { ref, shallowRef, watch, onUnmounted } from "vue";
import ResetTrimCells from "./ResetTrimCells.vue";
import { TextMetricCache } from "../lib/resetTrim/textMetrics";
import { measureColumns } from "../lib/resetTrim/measureColumns";
import type { ResetTrimEngine } from "../lib/resetTrim/runtime";
import type { Snapshot, Page, Section } from "../lib/resetTrim/protocol";
const props = defineProps<{
  snapshot?: Snapshot;
  engine: ResetTrimEngine;
  busy: boolean;
}>();
const index = ref(0),
  summaryIndex = ref(0),
  timeline = shallowRef<Page>(),
  summary = shallowRef<Page>(),
  error = ref("");
// Retain only count widths so clearing the numbers does not rewrap pending prose.
const timelineDigits = ref(0),
  summaryDigits = ref(0);
const timelineTable = ref<HTMLTableElement>(),
  summaryTable = ref<HTMLTableElement>();
const timelineWidths = shallowRef<number[]>([]),
  summaryWidths = shallowRef<number[]>([]);
const slots = shallowRef<number[]>([]),
  summarySlots = shallowRef<number[]>([]);
const timelineCells = shallowRef<string[][]>([]);
const timelineKeys = [
  "equipment_id",
  "timestamp_utc",
  "held_seconds",
  "gap_after",
  "proof_active",
  "raw_fault",
  "streak_elapsed",
  "confirmed",
];
const summaryKeys = [
  "equipment_id",
  "fault_hours",
  "covered_hours",
  "active_hours",
  "fault_pct",
];
const metricEpoch = ref(0);
const metricCache = new TextMetricCache(
  2048,
  524288,
  () => metricEpoch.value++,
);
watch(
  () => props.engine,
  () => metricCache.clear(),
);
onUnmounted(() => metricCache.dispose());
let revision = 0;
watch(
  () => props.snapshot?.token,
  () => {
    index.value = 0;
    summaryIndex.value = 0;
  },
  { immediate: true },
);
watch(
  () => [
    props.snapshot?.token,
    index.value,
    summaryIndex.value,
    props.busy,
    metricEpoch.value,
  ],
  async () => {
    const current = ++revision;
    // During an edit keep only the already hidden, inert presentation cells.
    // The old snapshot/token is gone; the worker has released the old output.
    // A fresh full native result replaces these cells before becoming accessible.
    if (props.snapshot || !props.busy) {
      timeline.value = undefined;
      summary.value = undefined;
    }
    error.value = "";
    const snapshot = props.snapshot;
    if (!snapshot) {
      if (!props.busy) {
        timelineCells.value = [];
        metricCache.clear();
        timelineWidths.value = [];
        summaryWidths.value = [];
      }
      return;
    }
    timelineDigits.value = String(snapshot.timelineCount).length;
    summaryDigits.value = String(snapshot.summaryCount).length;
    try {
      const read = (section: Section, start: number) =>
        start === 0
          ? section === "timeline"
            ? snapshot.timeline
            : snapshot.summary
          : props.engine.window(snapshot.token, section, start, 200);
      // Page-zero rows already arrived atomically in this native snapshot.
      // Adopt them in this flush; RPC paging still waits for its fresh reply.
      let rows: Page, summaries: Page;
      if (index.value === 0 && summaryIndex.value === 0) {
        rows = snapshot.timeline;
        summaries = snapshot.summary;
      } else {
        timelineCells.value = [];
        [rows, summaries] = await Promise.all([
          read("timeline", index.value),
          read("source_summary", summaryIndex.value),
        ]);
      }
      if (current === revision) {
        if (
          slots.value.length !== rows.rows.length ||
          slots.value[0] !== rows.start
        )
          slots.value = rows.rows.map((_, offset) => rows.start + offset);
        if (
          summarySlots.value.length !== summaries.rows.length ||
          summarySlots.value[0] !== summaries.start
        )
          summarySlots.value = summaries.rows.map(
            (_, offset) => summaries.start + offset,
          );
        const rendered = rows.rows.map((row) =>
          timelineKeys.map((key) => cell(row, key)),
        );
        const previous = timelineCells.value;
        // Compare every freshly computed native display value. Reuse only identical
        // presentation arrays so pending identity updates do not redraw those cells.
        timelineCells.value = rendered.map((cells, i) =>
          previous[i]?.length === cells.length &&
          cells.every((text, column) => text === previous[i][column])
            ? previous[i]
            : cells,
        );
        timelineWidths.value = measureColumns(
          timelineTable.value,
          ["Response index", ...timelineKeys],
          rendered.map((cells, offset) => [
            String(rows.start + offset),
            ...cells,
          ]),
          metricCache,
        );
        summaryWidths.value = measureColumns(
          summaryTable.value,
          summaryKeys,
          summaries.rows.map((row) => summaryKeys.map((key) => cell(row, key))),
          metricCache,
        );
        timeline.value = rows;
        summary.value = summaries;
      }
    } catch (value) {
      metricCache.clear();
      if (current === revision) error.value = String(value);
    }
  },
  { immediate: true },
);
function cell(row: Page["rows"][number] | undefined, key: string): string {
  if (!row) return "";
  const value = (row as unknown as Record<string, unknown>)[key];
  return value === null
    ? "NULL"
    : Object.is(value, -0)
      ? "-0.0"
      : String(value);
}
</script>
<template>
  <section
    v-show="snapshot || busy"
    :class="{ pending: !snapshot }"
    :inert="!snapshot"
    :aria-hidden="!snapshot"
    aria-label="Exact native RESET/TRIM result"
    :data-token="timeline ? snapshot?.token : undefined"
    :data-view-index="snapshot ? timeline?.start : undefined"
  >
    <h4>Actual native retrospective result</h4>
    <p>
      <span class="count" :style="{ width: `${timelineDigits}ch` }">{{
        snapshot?.timelineCount
      }}</span>
      timeline rows;
      <span class="count" :style="{ width: `${summaryDigits}ch` }">{{
        snapshot?.summaryCount
      }}</span>
      equipment summaries. At most 200 consecutive response rows per table are
      displayed; the worker retains the complete native result for export.
      Timeline identity, timestamp and original input order come directly from
      native output.
    </p>
    <p>
      Flags remain native 0/1. NULL is distinct from a decimal zero string.
      Summary strings retain every source NUMERIC digit and trailing zero; they
      are never converted to floating point.
    </p>
    <label v-if="snapshot?.timelineCount || (busy && slots.length)"
      >Timeline row scrubber<input
        v-model.number="index"
        type="range"
        min="0"
        :max="(snapshot?.timelineCount ?? 1) - 1"
        step="1"
    /></label>
    <label v-if="snapshot?.timelineCount || (busy && slots.length)"
      >Original response row index<input
        v-model.number="index"
        type="number"
        min="0"
        :max="(snapshot?.timelineCount ?? 1) - 1"
        step="1"
    /></label>
    <div
      class="table-scroll"
      tabindex="0"
      role="region"
      aria-label="Native RESET/TRIM timeline"
    >
      <table
        ref="timelineTable"
        :style="{
          tableLayout: timelineWidths.length ? 'fixed' : 'auto',
          width: timelineWidths.length
            ? `${timelineWidths.reduce((a, b) => a + b, 0)}px`
            : '100%',
        }"
      >
        <colgroup>
          <col
            v-for="(width, i) in timelineWidths"
            :key="i"
            :style="{ width: `${width}px` }"
          />
        </colgroup>
        <caption>
          Native timeline (seconds; no invented endpoint hold)
        </caption>
        <thead>
          <tr>
            <th>Response index</th>
            <th v-for="key in timelineKeys" :key="key">{{ key }}</th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="(original, offset) in slots"
            :key="original"
            :data-native-row="snapshot && timeline ? original : undefined"
          >
            <td>{{ timeline ? original : "" }}</td>
            <ResetTrimCells :cells="timelineCells[offset] ?? []" />
          </tr>
        </tbody>
      </table>
    </div>
    <label v-if="snapshot?.summaryCount || (busy && summarySlots.length)"
      >Summary row index<input
        v-model.number="summaryIndex"
        type="number"
        min="0"
        :max="(snapshot?.summaryCount ?? 1) - 1"
        step="1"
    /></label>
    <div
      class="table-scroll"
      tabindex="0"
      role="region"
      aria-label="Native RESET/TRIM source summaries"
    >
      <table
        ref="summaryTable"
        :style="{
          tableLayout: summaryWidths.length ? 'fixed' : 'auto',
          width: summaryWidths.length
            ? `${summaryWidths.reduce((a, b) => a + b, 0)}px`
            : '100%',
        }"
      >
        <colgroup>
          <col
            v-for="(width, i) in summaryWidths"
            :key="i"
            :style="{ width: `${width}px` }"
          />
        </colgroup>
        <caption>
          Exact source summaries; hours and percent
        </caption>
        <thead>
          <tr>
            <th v-for="key in summaryKeys" :key="key">{{ key }}</th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="(original, offset) in summarySlots"
            :key="original"
            :data-summary-row="snapshot && summary ? original : undefined"
          >
            <td v-for="key in summaryKeys" :key="key">
              <code>{{ cell(summary?.rows[offset], key) }}</code>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <p v-if="error" role="alert">{{ error }}</p>
  </section>
</template>
<style scoped lang="scss">
.count {
  display: inline-block;
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
}
.pending {
  visibility: hidden;
}
.table-scroll {
  max-width: 100%;
  overflow-x: auto;
}
table {
  border-collapse: collapse;
  font-family: monospace;
  font-size: inherit;
}
table code,
td {
  font: inherit;
}
th,
td {
  padding: 0.35rem;
  text-align: left;
  white-space: nowrap;
}
.count::before,
td::before,
code::before {
  // Keep the line box without changing selector matches when values clear.
  content: "\00a0";
  display: inline-block;
  width: 0;
}
label {
  display: grid;
  gap: 0.3rem;
  margin-block: 0.7rem;
}
input {
  width: 100%;
  min-width: 0;
  box-sizing: border-box;
}
</style>
