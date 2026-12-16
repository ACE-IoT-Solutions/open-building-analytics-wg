/** Original source-input/Evaluate to complete DOM endpoint, retaining first/cold UI. */
import type { Sample } from "./types";
import type { Fixture } from "./fixtures";
export async function measureUI(
  fixtures: Pick<Fixture, "sample" | "requestJson" | "presentation">[],
): Promise<Sample[]> {
  const root = document.querySelector(".unitary-szvav")!;
  const textarea = root.querySelector("textarea")!;
  const button = [...root.querySelectorAll("button")].find(
    (b) => b.textContent?.trim() === "Evaluate native SZVAV",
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
  const results: Sample[] = [];
  for (const fixture of fixtures) {
    const record = await new Promise<Sample>((resolve) =>
      requestAnimationFrame(() => {
        const previous = root
          .querySelector("[data-token]")
          ?.getAttribute("data-token");
        const began = performance.now();
        const coldScope =
          results.length === 0
            ? "first UI includes worker creation/init; no seed"
            : "fresh translated source on existing UI worker";
        const timeout = setTimeout(() => {
          observer.disconnect();
          resolve({
            phase: "ui",
            sample: fixture.sample,
            elapsedMs: performance.now() - began,
            complete: false,
            error:
              root.querySelector('[role="alert"]')?.textContent ??
              "Both complete native panels timed out",
            coldScope,
          });
        }, 10000);
        const observer = new MutationObserver(() => {
          const ended = performance.now();
          const active = root.querySelector<HTMLElement>("[data-token]");
          if (
            !active ||
            active.getAttribute("data-token") === previous ||
            !active.getClientRects().length ||
            active.closest('[inert],[hidden],[aria-hidden="true"]')
          )
            return;
          for (const [label, expected] of [
            ["Native observation rows", fixture.presentation.rows.rows],
            ["Native held segments", fixture.presentation.segments.rows],
          ] as const) {
            const panel = active.querySelector(`[aria-label="${label}"]`);
            if (!panel) return;
            const fields = [...panel.querySelectorAll("thead th")]
              .map((th) => th.textContent!.trim())
              .slice(1);
            const wanted = Object.keys(expected[0]);
            const rows = [...panel.querySelectorAll("tbody tr")];
            if (
              rows.length !== 200 ||
              fields.length !== wanted.length ||
              new Set(fields).size !== wanted.length ||
              !wanted.every((k) => fields.includes(k))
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
          resolve({
            phase: "ui",
            sample: fixture.sample,
            elapsedMs: ended - began,
            complete: true,
            token: active.getAttribute("data-token")!,
            coldScope,
          });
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
    );
    results.push(record);
    await window.__retainSZVAVSample(record);
  }
  return results;
}
