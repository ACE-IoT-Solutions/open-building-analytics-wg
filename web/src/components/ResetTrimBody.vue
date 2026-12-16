<script lang="ts">
import {
  defineComponent,
  h,
  onUnmounted,
  onUpdated,
  withMemo,
  type PropType,
  type VNode,
} from "vue";

export default defineComponent({
  props: {
    cells: {
      type: Array as PropType<readonly (readonly string[])[]>,
      default: undefined,
    },
    originals: { type: Array as PropType<readonly number[]>, required: true },
    active: Boolean,
    summary: Boolean,
  },
  setup(props) {
    // withMemo and renderer unmount must share this component's real cache.
    let ownedCache: VNode[] | undefined;
    let used = 0;
    onUpdated(() => {
      // Unmount can write undefined into removed indexes during the patch.
      if (ownedCache) ownedCache.length = used;
    });
    onUnmounted(() => {
      if (ownedCache) ownedCache.length = 0;
      ownedCache = undefined;
    });
    return (_context: unknown, renderCache: VNode[]) => {
      ownedCache = renderCache;
      const columns = props.summary ? 5 : 9;
      used = props.originals.length * columns;
      const rows = props.originals.map((original, offset) =>
        h(
          "tr",
          {
            key: original,
            "data-native-row":
              props.active && !props.summary ? original : undefined,
            "data-summary-row":
              props.active && props.summary ? original : undefined,
          },
          Array.from({ length: columns }, (_, column) => {
            const text = props.cells?.[offset]?.[column] ?? "";
            return withMemo(
              [original, column, text, props.summary],
              () =>
                h(
                  "td",
                  { key: column },
                  props.summary ? [h("code", null, text)] : text,
                ),
              renderCache,
              offset * columns + column,
            );
          }),
        ),
      );
      renderCache.length = used;
      return h("tbody", null, rows);
    };
  },
});
</script>
<style scoped lang="scss">
table code,
td {
  font: inherit;
}
td {
  padding: 0.35rem;
  text-align: left;
  white-space: nowrap;
}
td::before,
code::before {
  // Preserve the original line box even when presentation values clear.
  content: "\00a0";
  display: inline-block;
  width: 0;
}
</style>
