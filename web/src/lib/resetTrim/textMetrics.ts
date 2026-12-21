/** Bounded presentation widths only. Never retains native rows or assessed values. */
export class TextMetricCache {
  private canvasContext: CanvasRenderingContext2D | null | undefined;
  private widths = new Map<string, number>();
  private bytes = 0;
  private fontState = "";
  private faces = new WeakMap<FontFace, number>();
  private faceSequence = 0;
  private fonts = typeof document === "undefined" ? undefined : document.fonts;
  private viewport = typeof window === "undefined" ? undefined : window;
  private changed = () => {
    this.clear();
    this.onInvalidate?.();
  };
  constructor(
    private maxEntries = 2048,
    private maxBytes = 524288,
    private onInvalidate?: () => void,
  ) {
    for (const event of ["loading", "loadingdone", "loadingerror"])
      this.fonts?.addEventListener(event, this.changed);
    this.viewport?.addEventListener("resize", this.changed);
  }
  get size() {
    return this.widths.size;
  }
  context() {
    if (this.canvasContext === undefined)
      this.canvasContext = document.createElement("canvas").getContext("2d");
    return this.canvasContext;
  }
  get estimatedBytes() {
    return this.bytes;
  }
  refreshFonts() {
    const faces: unknown[][] = [];
    this.fonts?.forEach((face) => {
      if (!this.faces.has(face)) this.faces.set(face, ++this.faceSequence);
      const variation = Reflect.get(face, "variationSettings");
      faces.push([
        this.faces.get(face),
        face.status,
        face.family,
        face.style,
        face.weight,
        face.stretch,
        face.unicodeRange,
        face.featureSettings,
        typeof variation === "string" ? variation : "",
        face.ascentOverride,
        face.descentOverride,
        face.lineGapOverride,
      ]);
    });
    const state = JSON.stringify([
      this.fonts?.status,
      faces,
      typeof devicePixelRatio === "number" ? devicePixelRatio : 1,
      typeof document === "undefined" ? "" : document.documentElement.lang,
      typeof document === "undefined" ? "" : document.documentElement.dir,
    ]);
    if (state !== this.fontState) {
      this.clear();
      this.fontState = state;
    }
    return this.fonts?.status === "loaded";
  }
  width(font: string, text: string, measure: () => number, enabled = true) {
    const key = JSON.stringify([font, text]);
    const cached = enabled ? this.widths.get(key) : undefined;
    if (cached !== undefined) return cached;
    const width = measure();
    const bytes = 2 * key.length + 48;
    if (
      !enabled ||
      !Number.isFinite(width) ||
      bytes > this.maxBytes ||
      this.maxEntries < 1
    )
      return width;
    while (
      this.widths.size >= this.maxEntries ||
      this.bytes + bytes > this.maxBytes
    ) {
      const first = this.widths.keys().next().value;
      if (first === undefined) break;
      this.widths.delete(first);
      this.bytes -= 2 * first.length + 48;
    }
    this.widths.set(key, width);
    this.bytes += bytes;
    return width;
  }
  clear() {
    this.widths.clear();
    this.bytes = 0;
  }
  dispose() {
    this.clear();
    this.canvasContext = undefined;
    for (const event of ["loading", "loadingdone", "loadingerror"])
      this.fonts?.removeEventListener(event, this.changed);
    this.viewport?.removeEventListener("resize", this.changed);
  }
}
