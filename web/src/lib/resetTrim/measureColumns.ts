import type { TextMetricCache } from "./textMetrics";
/** Presentation widths only. Never derive or modify native assessments. */
export function measureColumns(
  table: HTMLTableElement | undefined,
  headers: string[],
  rows: string[][],
  cache?: TextMetricCache,
): number[] {
  if (!table) return [];
  const cacheable = cache?.refreshFonts() ?? false;
  const context = cache
    ? cache.context()
    : document.createElement("canvas").getContext("2d");
  if (!context) return [];
  function font(style: CSSStyleDeclaration) {
    const letterSpacing = style.letterSpacing;
    return {
      font: style.font,
      fontKerning: style.fontKerning as CanvasFontKerning,
      letterSpacing: letterSpacing === "normal" ? "0px" : letterSpacing,
    };
  }
  const dataStyle = getComputedStyle(table),
    dataFont = font(dataStyle);
  let descriptor = "";
  function configure(style: ReturnType<typeof font>) {
    context!.font = style.font;
    context!.fontKerning = style.fontKerning;
    context!.letterSpacing = style.letterSpacing;
    descriptor = JSON.stringify([
      context!.font,
      context!.fontKerning,
      context!.letterSpacing,
      context!.direction,
    ]);
  }
  function measured(text: string) {
    // Match nowrap HTML whitespace processing, conservatively retaining edge spaces.
    const normalized = text.replace(/[\t\n\r\f ]+/g, " ");
    const measure = () => {
      const metrics = context!.measureText(normalized);
      const ink =
        metrics.actualBoundingBoxLeft + metrics.actualBoundingBoxRight;
      return Math.max(metrics.width, Number.isFinite(ink) ? ink : 0);
    };
    return cache
      ? cache.width(descriptor, normalized, measure, cacheable)
      : measure();
  }
  return headers.map((header, index) => {
    const cell = table.tHead?.rows[0]?.cells[index];
    const style = cell ? getComputedStyle(cell) : dataStyle;
    const padding =
      parseFloat(style.paddingLeft) +
      parseFloat(style.paddingRight) +
      parseFloat(style.borderLeftWidth) +
      parseFloat(style.borderRightWidth);
    configure(cell ? font(style) : dataFont);
    let width = measured(header);
    configure(dataFont);
    const seen = new Set<string>();
    for (const row of rows) {
      const text = row[index] ?? "";
      if (!seen.has(text)) {
        seen.add(text);
        width = Math.max(width, measured(text));
      }
    }
    return Math.ceil(width + padding + 2);
  });
}
