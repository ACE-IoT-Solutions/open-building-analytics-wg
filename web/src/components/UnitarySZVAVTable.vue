<script setup lang="ts">
import type { Page } from "../lib/unitary-szvav/protocol";
defineProps<{ title: string; fields: string[]; page: Page; count: number }>();
const emit = defineEmits<{ read: [start: number] }>();
function display(value: unknown): string {
  if (value === null) return "null";
  if (typeof value === "number")
    return Object.is(value, -0) ? "-0.0" : String(value);
  if (Array.isArray(value)) return "[" + value.map(display).join(", ") + "]";
  if (typeof value === "object" && value)
    return (
      "{" +
      Object.entries(value)
        .map(([key, item]) => JSON.stringify(key) + ": " + display(item))
        .join(", ") +
      "}"
    );
  return JSON.stringify(value) ?? "";
}
</script>
<template>
  <section :aria-label="title">
    <h4>{{ title }}: {{ count }} native records</h4>
    <label
      >Original native record index
      <input
        type="number"
        min="0"
        :max="Math.max(0, count - 1)"
        :value="page.start"
        :disabled="!count"
        @change="
          emit('read', Number(($event.target as HTMLInputElement).value))
        "
      />
    </label>
    <div
      class="table-scroll"
      role="region"
      tabindex="0"
      :aria-label="title + ' table, scroll horizontally for every field'"
    >
      <table>
        <caption>
          {{
            title
          }}
        </caption>
        <thead>
          <tr>
            <th scope="col">Native index</th>
            <th v-for="field in fields" :key="field" scope="col">
              {{ field }}
            </th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="(row, index) in page.rows"
            :key="page.start + index"
            :data-native-index="page.start + index"
          >
            <td>{{ page.start + index }}</td>
            <td v-for="field in fields" :key="field">
              <code>{{ display(row[field]) }}</code>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <p>
      At most 200 records are shown. Every original index remains reachable;
      exact native serialization is available in the complete response download.
    </p>
  </section>
</template>
<style scoped lang="scss">
.table-scroll {
  max-width: 100%;
  overflow-x: auto;
}
table {
  border-collapse: collapse;
  font-family: monospace;
}
th,
td {
  border: 1px solid var(--color-border, #999);
  padding: 0.35rem;
  text-align: left;
  vertical-align: top;
  white-space: pre;
}
code {
  white-space: pre;
  overflow: visible;
  text-overflow: unset;
  max-width: none;
}
input {
  max-width: 12rem;
}
</style>
