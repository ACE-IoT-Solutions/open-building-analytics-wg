/** Timing endpoint includes ALL200 observations AND ALL200 segments, every native field. */
export async function measureFCUUI(
  fixtures: {
    requestJson: string;
    rows: Record<string, unknown>[];
    segments: Record<string, unknown>[];
  }[],
) {
  const root = document.querySelector(".unitary-fcu")!,
    textarea = root.querySelector("textarea")!,
    button = [...root.querySelectorAll("button")].find(
      (b) => b.textContent?.trim() === "Evaluate native FCU",
    )!;
  const same = (a: unknown, b: unknown): boolean => {
    if (typeof a === "number" && typeof b === "number") return Object.is(a, b);
    if (
      a === null ||
      b === null ||
      typeof a !== "object" ||
      typeof b !== "object"
    )
      return a === b;
    const x = a as Record<string, unknown>,
      y = b as Record<string, unknown>;
    return (
      Object.keys(x).length === Object.keys(y).length &&
      Object.keys(x).every((k) => k in y && same(x[k], y[k]))
    );
  };
  const measured: number[] = [];
  for (let i = 0; i < 20; i++) {
    const fixture = fixtures[i];
    measured.push(
      await new Promise<number>((resolve, reject) =>
        requestAnimationFrame(() => {
          const previous = root
              .querySelector("[data-token]")
              ?.getAttribute("data-token"),
            began = performance.now();
          const timeout = setTimeout(() => {
            observer.disconnect();
            reject(new Error("Both complete200record panels timed out"));
          }, 10000);
          const observer = new MutationObserver(() => {
            const ended = performance.now(),
              active = root.querySelector("[data-token]");
            if (!active || active.getAttribute("data-token") === previous)
              return;
            for (const [label, expected] of [
              ["Native observation rows", fixture.rows],
              ["Native held segments", fixture.segments],
            ] as const) {
              const panel = active.querySelector(`[aria-label="${label}"]`);
              if (!panel) return;
              const fields = [...panel.querySelectorAll("thead th")]
                  .map((th) => th.textContent!.trim())
                  .slice(1),
                rows = [...panel.querySelectorAll("tbody tr")];
              if (
                rows.length !== 200 ||
                fields.length !== Object.keys(expected[0]).length
              )
                return;
              for (let row = 0; row < 200; row++) {
                const cells = [...rows[row].querySelectorAll("td")];
                if (
                  cells.length !== fields.length + 1 ||
                  cells[0].textContent !== String(row)
                )
                  return;
                for (let col = 0; col < fields.length; col++) {
                  let value: unknown;
                  try {
                    value = JSON.parse(cells[col + 1].textContent!);
                  } catch {
                    return;
                  }
                  if (!same(value, expected[row][fields[col]])) return;
                }
              }
            }
            observer.disconnect();
            clearTimeout(timeout);
            resolve(ended - began);
          });
          observer.observe(root, {
            subtree: true,
            childList: true,
            attributes: true,
            characterData: true,
          });
          textarea.value = fixture.requestJson;
          textarea.dispatchEvent(new Event("input", { bubbles: true }));
          queueMicrotask(() => button.click());
        }),
      ),
    );
  }
  const sorted = [...measured].sort((a, b) => a - b);
  return {
    measured,
    warmups: 0,
    samples: 20,
    p95: sorted[18],
    median: sorted[10],
    budgetMs: 16.7,
    observationRows: 200,
    segmentRows: 200,
  };
}
