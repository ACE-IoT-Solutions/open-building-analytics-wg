<script setup lang="ts">
import type { Rule } from "../lib/content";
defineProps<{ rule: Rule }>();
</script>
<template>
  <p>
    Completed forward holds label rows retrospectively, including the current
    row's future interval in confirmation. The final row holds no duration; gaps
    over one hour contribute no hold and break the streak. Only SAT deviation
    has a startup row bank; a timestamp gap does not reset that bank.
  </p>
  <p>
    Exact source summaries retain three members for duct-high and fan-command
    mismatch, four for the other screens, or null for an empty SQL grouping.
    Common SI counters come from source totals before division into hours.
    Covered time can exceed active time and does not measure sensor
    completeness.
  </p>
  <p>
    {{
      (rule.figureData.timing as { textAlternative?: string })?.textAlternative
    }}
  </p>
</template>
