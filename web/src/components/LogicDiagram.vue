<script setup lang="ts">
import { computed } from "vue";
const props = defineProps<{
  purpose?: "eligibility";
  graph: {
    nodes: { id: string; label: string }[];
    edges: { from: string; to: string }[];
  };
}>();
const layout = computed(() => {
  const depth = (id: string): number => {
    const inputs = props.graph.edges.filter((edge) => edge.to === id);
    return inputs.length
      ? 1 + Math.max(...inputs.map((edge) => depth(edge.from)))
      : 0;
  };
  const columns = new Map<number, string[]>();
  for (const node of props.graph.nodes) {
    const level = depth(node.id);
    columns.set(level, [...(columns.get(level) || []), node.id]);
  }
  const height =
    Math.max(...Array.from(columns.values(), (column) => column.length)) * 70 +
    30;
  const width = columns.size * 245;
  return {
    width,
    height,
    nodes: props.graph.nodes.map((node) => {
      const level = depth(node.id);
      const column = columns.get(level)!;
      return {
        ...node,
        x: level * 245 + 5,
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
    <svg
      :viewBox="`0 0 ${layout.width} ${layout.height}`"
      role="img"
      :aria-label="
        purpose === 'eligibility'
          ? 'Input eligibility graph; only true permits fault assessment'
          : 'Rule expression graph; inputs flow left to right into comparisons and the final predicate'
      "
    >
      <path
        v-for="(edge, index) in graph.edges"
        :key="index"
        :d="`M${point(edge.from).x + 215},${point(edge.from).y} H${point(edge.to).x - 10} V${point(edge.to).y} H${point(edge.to).x}`"
        fill="none"
        stroke="currentColor"
      />
      <g
        v-for="node in layout.nodes"
        :key="node.id"
        :transform="`translate(${node.x},${node.y})`"
      >
        <rect
          width="215"
          height="46"
          y="-23"
          rx="5"
          fill="var(--oba-bg-panel)"
          stroke="var(--oba-brand-orange)"
        />
        <text
          x="8"
          y="4"
          fill="currentColor"
          :font-size="node.label.length > 24 ? 8 : 11"
        >
          {{ node.label }}
        </text>
      </g>
    </svg>
    <figcaption v-if="purpose === 'eligibility'">
      Inputs → arithmetic and comparisons → eligibility. Only true permits
      assessment; false or unknown yields an unassessed output.
    </figcaption>
    <figcaption v-else>
      Inputs → arithmetic and comparisons → raw predicate. Gates, windows and
      confirmation are separate pipeline stages.
    </figcaption>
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
