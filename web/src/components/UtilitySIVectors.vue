<script setup lang="ts">
import type { Rule } from "../lib/content";
defineProps<{ presentation: NonNullable<Rule["utilitySIPresentation"]> }>();
</script>
<template>
  <section aria-label="Utility SI aggregate examples">
    <section
      v-if="presentation.figures?.length"
      aria-label="Original utility teaching diagrams"
      class="utility-teaching-figures"
    >
      <h2>Inputs and aggregation</h2>
      <p>
        Focus a diagram and use the arrow keys to inspect it on a small screen.
      </p>
      <figure v-for="figure in presentation.figures" :key="figure.kind">
        <figcaption>{{ figure.title }}</figcaption>
        <div
          class="utility-figure-scroll"
          role="region"
          :aria-label="figure.title"
          tabindex="0"
        >
          <img :src="figure.url" :alt="figure.alt" width="940" height="340" />
        </div>
        <a :href="figure.url" download>Download original SVG · CC BY 4.0</a>
      </figure>
    </section>
    <h2>Literal multi-relation aggregate examples</h2>
    <p>{{ presentation.coverage }}</p>
    <p>{{ presentation.readiness }}</p>
    <p>
      The request contains separate history and utility relations. Both history
      roles are optional. Header matches do not verify bills, equipment scope,
      units or temporal support. The fixed 720 proxy is not measured fault time.
      <a href="#conformance"
        >Inspect named SQL aggregate conformance evidence.</a
      >
    </p>
    <details v-for="item in presentation.examples" :key="item.id">
      <summary>{{ item.title }} ({{ item.kind }})</summary>
      <p>These are stored hand expectations, not a browser assessment.</p>
      <h3>Complete typed request</h3>
      <pre>{{ item.requestJson }}</pre>
      <h3>Whole aggregate expected result</h3>
      <pre>{{ item.expectedJson }}</pre>
      <details>
        <summary>Typed SQL result documentation</summary>
        <pre>{{ item.typedSqlJson }}</pre>
      </details>
      <ul>
        <li v-for="(url, name) in item.links" :key="name">
          <a :href="url" download>{{ name }} JSON</a>
        </li>
      </ul>
    </details>
  </section>
</template>
