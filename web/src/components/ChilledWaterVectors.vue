<script setup lang="ts">
import type { Rule } from "../lib/content";
defineProps<{ presentation: NonNullable<Rule["chilledWaterPresentation"]> }>();
</script>
<template>
  <section aria-labelledby="chw-source-cases">
    <h2 id="chw-source-cases">Literal chilled-water source cases</h2>
    <p>
      These 66 cases retain complete requests, source evidence references and
      expected aggregate or refusal envelopes. Expected decimal strings remain
      literal. These downloads do not provide sample fault-state arrays. The
      separate aggregate workspace checks its native profile before evaluation.
      Consult the implementation records for current availability.
    </p>
    <ul>
      <li v-for="example in presentation.examples" :key="example.id">
        {{ example.id }} ({{ example.kind }})
        <span v-for="file in example.files" :key="file.name">
          ·
          <a :href="file.url" download :data-sha256="file.sha256">{{
            file.name
          }}</a>
        </span>
      </li>
    </ul>
  </section>
</template>
