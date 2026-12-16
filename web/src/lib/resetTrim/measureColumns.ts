/** Presentation widths only. Never derive or modify native assessments. */
export function measureColumns(
  table: HTMLTableElement | undefined,
  headers: string[],
  rows: string[][],
): number[] {
  if (!table) return [];
  const canvas = document.createElement("canvas"),
    context = canvas.getContext("2d");
  if (!context) return [];
  const dataStyle = getComputedStyle(table);
  function measured(text: string, style: CSSStyleDeclaration) {
    context!.font = style.font;
    context!.fontKerning = style.fontKerning as CanvasFontKerning;
    context!.letterSpacing =
      style.letterSpacing === "normal" ? "0px" : style.letterSpacing;
    // Match nowrap HTML whitespace processing, conservatively retaining edge spaces.
    const metrics = context!.measureText(text.replace(/[\t\n\r\f ]+/g, " "));
    const ink = metrics.actualBoundingBoxLeft + metrics.actualBoundingBoxRight;
    return Math.max(metrics.width, Number.isFinite(ink) ? ink : 0);
  }
  return headers.map((header, index) => {
    const cell = table.tHead?.rows[0]?.cells[index];
    const style = cell ? getComputedStyle(cell) : dataStyle;
    const padding =
      parseFloat(style.paddingLeft) +
      parseFloat(style.paddingRight) +
      parseFloat(style.borderLeftWidth) +
      parseFloat(style.borderRightWidth);
    let width = measured(header, style);
    const seen = new Set<string>();
    for (const row of rows) {
      const text = row[index] ?? "";
      if (!seen.has(text)) {
        seen.add(text);
        width = Math.max(width, measured(text, dataStyle));
      }
    }
    return Math.ceil(width + padding + 2);
  });
}
