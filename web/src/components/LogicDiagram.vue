<script setup lang="ts">
import { computed } from "vue";
const props = defineProps<{
  purpose?: "eligibility" | "source";
  viewerId?: string;
  viewerLabel?: string;
  graph: {
    nodes: { id: string; label: string }[];
    edges: { from: string; to: string }[];
  };
}>();
const boxWidth = 200;
const columnWidth = 240;
const viewerName = computed(
  () =>
    props.viewerLabel ||
    (props.purpose === "eligibility"
      ? "Input eligibility diagram viewer"
      : props.purpose === "source"
        ? "Source-wire expression diagram viewer"
        : "Rule expression diagram viewer"),
);
const instructionsId = computed(() =>
  props.viewerId
    ? `${props.viewerId}-pan-instructions`
    : props.purpose === "eligibility"
      ? "eligibility-pan-instructions"
      : props.purpose === "source"
        ? "source-pan-instructions"
        : "predicate-pan-instructions",
);
function wrapLabel(label: string): string[] {
  const lines: string[] = [];
  let rest = label;
  while (rest.length > 24) {
    const boundary = Math.max(
      rest.lastIndexOf("_", 23),
      rest.lastIndexOf(" ", 23),
    );
    const end = boundary >= 12 ? boundary + 1 : 24;
    lines.push(rest.slice(0, end).trimEnd());
    rest = rest.slice(end).trimStart();
  }
  lines.push(rest);
  return lines;
}
const layout = computed(() => {
  const depth = (id: string): number => {
    const inputs = props.graph.edges.filter((edge) => edge.to === id);
    return inputs.length
      ? 1 + Math.max(...inputs.map((edge) => depth(edge.from)))
      : 0;
  };
  const columns = new Map<number, string[]>();
  const labels = new Map(
    props.graph.nodes.map((node) => [node.id, wrapLabel(node.label)]),
  );
  for (const node of props.graph.nodes) {
    const level = depth(node.id);
    columns.set(level, [...(columns.get(level) || []), node.id]);
  }
  const boxHeight = (id: string) =>
    Math.max(48, labels.get(id)!.length * 16 + 24);
  const rowSpacing =
    Math.max(48, ...props.graph.nodes.map((node) => boxHeight(node.id))) + 24;
  const height =
    Math.max(1, ...Array.from(columns.values(), (column) => column.length)) *
      rowSpacing +
    30;
  return {
    width: Math.max(1, columns.size) * columnWidth,
    height,
    nodes: props.graph.nodes.map((node) => {
      const level = depth(node.id);
      const column = columns.get(level)!;
      return {
        ...node,
        lines: labels.get(node.id)!,
        height: boxHeight(node.id),
        x: level * columnWidth + 5,
        y:
          ((column.indexOf(node.id) + 0.5) * (height - 30)) / column.length +
          15,
      };
    }),
  };
});
const point = (id: string) =>
  layout.value.nodes.find((node) => node.id === id)!;
</script>
<template>
  <figure>
    <div
      class="logic-scroll"
      role="region"
      :aria-label="viewerName"
      :aria-describedby="instructionsId"
      tabindex="0"
    >
      <svg
        :viewBox="`0 0 ${layout.width} ${layout.height}`"
        :style="{ minWidth: `${layout.width}px` }"
        role="img"
        :aria-label="
          purpose === 'eligibility'
            ? 'Input eligibility graph; only true permits fault assessment'
            : purpose === 'source'
              ? 'Source expression graph; source-wire operands flow into the authored row condition'
              : 'Rule expression graph; inputs flow left to right into comparisons and the final predicate'
        "
      >
        <path
          v-for="(edge, index) in graph.edges"
          :key="index"
          :d="`M${point(edge.from).x + boxWidth},${point(edge.from).y} H${point(edge.to).x - 10} V${point(edge.to).y} H${point(edge.to).x}`"
          fill="none"
          stroke="currentColor"
        />
        <g
          v-for="node in layout.nodes"
          :key="node.id"
          :transform="`translate(${node.x},${node.y})`"
          :aria-label="node.label"
        >
          <title>{{ node.label }}</title>
          <rect
            :width="boxWidth"
            :height="node.height"
            :y="-node.height / 2"
            rx="5"
            fill="var(--oba-bg-panel)"
            stroke="var(--oba-brand-orange)"
          />
          <text
            x="12"
            fill="currentColor"
            font-size="12"
            :aria-label="node.label"
            class="node-label"
          >
            <tspan
              v-for="(line, index) in node.lines"
              :key="index"
              x="12"
              :y="4 - ((node.lines.length - 1) * 16) / 2 + index * 16"
            >
              {{ line }}
            </tspan>
          </text>
        </g>
      </svg>
    </div>
    <figcaption v-if="purpose === 'eligibility'">
      Inputs → arithmetic and comparisons → eligibility. Only true permits
      assessment; false or unknown yields an unassessed output.
    </figcaption>
    <figcaption v-else-if="purpose === 'source'">
      Source-wire expression → SQL row condition. Source CASE/masking, row
      readiness and retrospective confirmation follow the named profile.
    </figcaption>
    <figcaption v-else>
      Inputs → arithmetic and comparisons → raw predicate. Gates, windows and
      confirmation are separate pipeline stages.
    </figcaption>
    <p :id="instructionsId" class="pan-instructions">
      Scroll to inspect the full graph. Focus the diagram and use left/right or
      up/down arrow keys to pan; labels retain their readable size.
    </p>
    <details>
      <summary>Text alternative</summary>
      <ul>
        <li v-for="node in graph.nodes" :key="node.id">
          {{ node.id }}: {{ node.label
          }}<span v-if="graph.edges.some((edge) => edge.to === node.id)"
            >; inputs
            {{
              graph.edges
                .filter((edge) => edge.to === node.id)
                .map((edge) => edge.from)
                .join(", ")
            }}</span
          >
        </li>
      </ul>
    </details>
  </figure>
</template>
<style scoped lang="scss">
.logic-scroll {
  width: 100%;
  max-width: 100%;
  max-height: min(70vh, 720px);
  overflow: auto;
  overscroll-behavior: contain;
  svg {
    display: block;
  }
}
.node-label {
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
}
.pan-instructions {
  font-size: 0.85rem;
}
</style>
