/** External diagnostic hooks only; no product code or acceptance endpoint changes. */
export function installHooks() {
  const RealWorker = window.Worker;
  window.__resetDiagnostic = { action: -1, stages: [], requests: [] };
  const mark = (phase) => {
    const d = window.__resetDiagnostic;
    const entry = { action: d.action, phase, at: performance.now() };
    entry.markAt = performance.mark(
      `resetdiag:${entry.action}:${phase}`,
    ).startTime;
    d.stages.push(entry);
  };
  window.Worker = class extends RealWorker {
    constructor(...args) {
      super(...args);
      this.addEventListener("message", ({ data }) => {
        if (data?.result?.timelineCount !== undefined) mark("reply");
      });
    }
    postMessage(...args) {
      const message = args[0];
      if (message?.type === "evaluate") {
        window.__resetDiagnostic.requests.push({
          action: window.__resetDiagnostic.action,
          requestJson: message.requestJson,
        });
        mark("postBegin");
      }
      const result = super.postMessage(...args);
      if (message?.type === "evaluate") mark("postEnd");
      return result;
    }
  };
}

/** Same callback-entry timestamp and complete200x9 check as the original strict test. */
export async function actions(expected) {
  const root = document.querySelector("#reset-trim-workspace");
  const input = document.querySelector("#reset-trim-confirm_min");
  const keys = [
    "equipment_id",
    "timestamp_utc",
    "held_seconds",
    "gap_after",
    "proof_active",
    "raw_fault",
    "streak_elapsed",
    "confirmed",
  ];
  const d = window.__resetDiagnostic;
  d.stages = [];
  d.requests = [];
  const measured = [];
  d.measured = measured;
  for (let index = 0; index < 20; index++) {
    d.action = index;
    const select = index % 2;
    const elapsed = await new Promise((resolve, reject) =>
      requestAnimationFrame(() => {
        const before = root
          .querySelector("[data-view-index]")
          ?.getAttribute("data-token");
        const began = performance.now();
        const inputMark = performance.mark(`resetdiag:${index}:input`);
        d.stages.push({
          action: index,
          phase: "input",
          at: began,
          markAt: inputMark.startTime,
        });
        const timeout = setTimeout(() => {
          observer.disconnect();
          reject(Error("Complete native table update timed out"));
        }, 2000);
        const observer = new MutationObserver(() => {
          const ended = performance.now();
          const view = root.querySelector('[data-view-index="0"]');
          if (!view || view.getAttribute("data-token") === before) return;
          const rows = [...view.querySelectorAll("[data-native-row]")];
          if (rows.length !== 200) return;
          for (let row = 0; row < 200; row++) {
            const cells = [...rows[row].querySelectorAll("td")];
            if (cells.length !== 9 || cells[0].textContent !== String(row))
              return;
            for (let key = 0; key < keys.length; key++)
              if (
                cells[key + 1].textContent !==
                String(expected[select].timeline[row][keys[key]])
              )
                return;
          }
          observer.disconnect();
          clearTimeout(timeout);
          // Mark delivery comes after verification; numeric ended retains original endpoint.
          const domMark = performance.mark(`resetdiag:${index}:domVerified`);
          d.stages.push({
            action: index,
            phase: "dom",
            at: ended,
            markAt: domMark.startTime,
          });
          resolve(ended - began);
        });
        observer.observe(root, {
          subtree: true,
          childList: true,
          attributes: true,
        });
        input.value = select === 0 ? "0" : "60";
        input.dispatchEvent(new Event("input", { bubbles: true }));
      }),
    );
    measured.push(elapsed);
    // Additional proof outside the original endpoint, no extra native evaluations.
    const view = root.querySelector('[data-view-index="0"]');
    if (view.getAttribute("aria-busy") === "true")
      throw Error("Ready view remains busy");
    const summary = [...view.querySelectorAll("[data-summary-row]")];
    const summaryKeys = [
      "equipment_id",
      "fault_hours",
      "covered_hours",
      "active_hours",
      "fault_pct",
    ];
    if (summary.length !== expected[select].summary.length)
      throw Error("Summary count");
    for (let row = 0; row < summary.length; row++) {
      const cells = [...summary[row].querySelectorAll("td")];
      if (cells.length !== 5) throw Error("Summary fields");
      for (let key = 0; key < 5; key++)
        if (
          cells[key].textContent !==
          String(expected[select].summary[row][summaryKeys[key]])
        )
          throw Error("Summary value");
    }
  }
  return {
    measured,
    stages: d.stages,
    requests: d.requests,
    rows: 2000,
    visibleConsecutiveRows: 200,
    warmups: 0,
    samples: 20,
    diagnosticOnly: true,
  };
}

/** Actual native export is a regression witness for this unchanged kernel, not new authority. */
export async function reference({ workerUrl, fixture }) {
  const worker = new Worker(workerUrl, { type: "module" });
  let id = 0;
  const ask = (message) =>
    new Promise((resolve, reject) => {
      const timer = setTimeout(
        () => reject(Error("Reference worker timeout")),
        30000,
      );
      worker.onmessage = ({ data }) => {
        clearTimeout(timer);
        if (data.error) reject(Error(JSON.stringify(data.error)));
        else resolve(data.result);
      };
      worker.postMessage({ id: ++id, ...message });
    });
  try {
    const result = [];
    for (const confirm_min of [0, 60]) {
      const requestJson = JSON.stringify({
        ...fixture.request,
        parameters: { ...fixture.request.parameters, confirm_min },
      });
      const snapshot = await ask({
        type: "evaluate",
        ruleId: fixture.ruleId,
        requestJson,
      });
      const exported = await ask({ type: "export", token: snapshot.token });
      const full = JSON.parse(exported.resultJson);
      if (snapshot.timelineCount !== 2000 || full.timeline.length !== 2000)
        throw Error("Complete2000 reference required");
      result.push({
        timeline: snapshot.timeline.rows,
        summary: snapshot.summary.rows,
        exported: exported.resultJson,
        requestJson,
      });
    }
    return result;
  } finally {
    worker.terminate();
  }
}
