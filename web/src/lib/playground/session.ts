import {
  computed,
  onBeforeUnmount,
  onMounted,
  ref,
  shallowRef,
  watch,
} from "vue";
import { jobProfile } from "./apar";
import { loadRule } from "../content";
import { nativeProfiles } from "./profiles";
import { Playground, download } from "./client";
import type {
  Dataset,
  Display,
  Evaluation,
  Job,
  Mapping,
  Profile,
  Sample,
} from "./types";
import { cell } from "./csv";
export function usePlayground() {
  const engine = new Playground();
  const ready = ref(false),
    busy = ref(false),
    error = ref(""),
    notice = ref("");
  const profiles = shallowRef<Profile[]>([]),
    samples = shallowRef<Sample[]>([]);
  const data = shallowRef<Dataset>(),
    evaluation = shallowRef<Evaluation>(),
    display = shallowRef<Display>();
  const jobs = ref<Job[]>([]),
    selected = ref(""),
    displayRole = ref("");
  const mapping = ref<Mapping>({
    version: 1,
    equipment: "",
    timestamp: { column: "", format: "iso" },
    roles: Object.create(null),
  });
  const required = computed(() => {
    const roles = new Map<string, import("./types").Role>();
    for (const job of jobs.value) {
      const base = profiles.value.find((p) => p.id === job.ruleId)!;
      let profile = base;
      try {
        profile = jobProfile(base, job);
      } catch {
        /* An incomplete edited binding is reported on evaluation. */
      }
      for (const role of profile.roles) {
        const existing = roles.get(role.name);
        roles.set(role.name, {
          ...role,
          optional: existing
            ? Boolean(existing.optional && role.optional)
            : Boolean(role.optional),
        });
      }
    }
    return [...roles.values()];
  });
  watch(
    required,
    (roles) => {
      for (const role of roles)
        if (!mapping.value.roles[role.name])
          mapping.value.roles[role.name] = { column: "", unit: role.unit };
    },
    { flush: "sync" },
  );
  const selectedProfile = computed(() =>
    profiles.value.find(
      (p) => p.id === jobs.value.find((j) => j.id === selected.value)?.ruleId,
    ),
  );
  function invalidate() {
    evaluation.value = undefined;
    display.value = undefined;
    void engine.request("invalidate").catch(() => undefined);
  }
  async function action(task: () => Promise<void>) {
    busy.value = true;
    error.value = "";
    try {
      await task();
    } catch (e) {
      error.value = (e as Error).message;
    } finally {
      busy.value = false;
    }
  }
  onMounted(() =>
    action(async () => {
      const paths = Object.keys(
        import.meta.glob("../../data/generated/rule-*.json"),
      );
      const cards = await Promise.all(
        paths.map((p) => loadRule(p.split("rule-")[1].replace(/\.json$/, ""))),
      );
      profiles.value = nativeProfiles(cards);
      await engine.request("boot", { profiles: profiles.value });
      const bundled: Sample[] = cards
        .filter((c) => profiles.value.some((p) => p.id === c.id))
        .map((card) => {
          const vector =
            card.vectors.find((v) => v.case.id === card.workedExample) ||
            card.vectors[0];
          const headers = Object.keys(vector.input[0]);
          const csv = [
            headers.map(cell).join(","),
            ...vector.input.map((r) =>
              headers.map((h) => cell(r[h])).join(","),
            ),
          ].join("\r\n");
          return {
            id: card.id,
            title: `${card.id}: ${vector.case.title}`,
            bytes: new TextEncoder().encode(csv).buffer,
            mapping: {
              version: 1,
              equipment: card.equipment[0],
              timestamp: { column: "timestamp_utc", format: "iso" },
              roles: Object.fromEntries(
                [
                  ...card.roles.required,
                  ...("profile" in card.pipeline ||
                  "sourceScreening" in card.pipeline
                    ? card.roles.optional
                    : []),
                ]
                  .filter((r) => headers.includes(r.name))
                  .map((r) => [r.name, { column: r.name, unit: r.unit }]),
              ),
            },
            jobs: [
              {
                id: `${card.id}-1`,
                ruleId: card.id,
                ...("apar" in card.pipeline && "aparBinding" in vector.case
                  ? {
                      aparBindingText: JSON.stringify(
                        vector.case.aparBinding,
                        null,
                        2,
                      ),
                    }
                  : {}),
                ...("sourceScreening" in card.pipeline &&
                "screeningBinding" in vector.case
                  ? {
                      screeningBindingText: JSON.stringify(
                        vector.case.screeningBinding,
                        null,
                        2,
                      ),
                    }
                  : {}),
                params:
                  "profile" in card.pipeline ||
                  "sourceScreening" in card.pipeline
                    ? {
                        ...vector.case.params,
                        ...(vector.case.pollSeconds != null
                          ? { pollSeconds: vector.case.pollSeconds }
                          : {}),
                      }
                    : Object.fromEntries(
                        card.parameters.map((p) => [
                          p.name,
                          vector.case.params[p.name] ?? p.default,
                        ]),
                      ),
              },
            ],
            note: `Authored conformance worked example (${vector.case.basis.kind} basis): ${vector.case.basis.derivation} Mapping and parameters are supplied by this authored example, not inferred from a building.`,
          };
        });
      for (const condition of ["baseline", "fault"]) {
        const response = await fetch(
          `${import.meta.env.BASE_URL}datasets/lbnl-sdahu/${condition}-raw-source-slice.csv`,
        );
        if (!response.ok)
          throw new Error("Unable to preload curated LBNL extract.");
        bundled.push({
          id: `lbnl-${condition}`,
          title: `LBNL SD-AHU ${condition}: source observations only`,
          bytes: await response.arrayBuffer(),
          note: "LBNL source-clock observations have no UTC offset. These extracts also lack qualified mode/state and equipment bindings needed for G36 assessment. No UTC, proof, state or fan-rise is fabricated. Inspect the columns; assessment is blocked until explicit qualified evidence is supplied. See the FC13 LBNL illustration for source, licenses and limits.",
        });
      }
      samples.value = bundled;
      ready.value = true;
    }),
  );
  function reset() {
    invalidate();
    data.value = undefined;
    notice.value = "";
    mapping.value = {
      version: 1,
      equipment: "",
      timestamp: { column: "", format: "iso" },
      roles: Object.create(null),
    };
    jobs.value = [];
    selected.value = "";
    displayRole.value = "";
  }
  async function ingest(bytes: ArrayBuffer, label: string) {
    reset();
    data.value = await engine.request<Dataset>("load", { bytes, label }, [
      bytes,
    ]);
  }
  async function upload(file: File) {
    await action(async () => {
      reset();
      await engine.request("clear");
      if (file.size > 64 * 1024 * 1024)
        throw new Error("CSV exceeds the 64 MiB local limit.");
      await ingest(await file.arrayBuffer(), file.name);
    });
  }
  async function sample(id: string) {
    await action(async () => {
      const item = samples.value.find((s) => s.id === id)!;
      await ingest(item.bytes.slice(0), item.title);
      notice.value = item.note;
      if (item.mapping) mapping.value = structuredClone(item.mapping);
      if (item.jobs) {
        jobs.value = structuredClone(item.jobs);
        selected.value = jobs.value[0].id;
      }
    });
  }
  function add(ruleId: string) {
    if (jobs.value.length >= 20) {
      error.value = "Maximum twenty configured jobs.";
      return;
    }
    const p = profiles.value.find((p) => p.id === ruleId)!;
    const id = `${ruleId}-${crypto.randomUUID()}`;
    jobs.value.push({
      id,
      ruleId,
      params: Object.fromEntries(p.parameters.map((p) => [p.name, p.default])),
    });
    for (const role of p.roles)
      if (!mapping.value.roles[role.name])
        mapping.value.roles[role.name] = { column: "", unit: role.unit };
    selected.value = id;
    invalidate();
  }
  async function view(start = 0) {
    if (!selected.value) return;
    await action(async () => {
      display.value = await engine.request<Display>("view", {
        id: selected.value,
        role: displayRole.value,
        start,
      });
    });
  }
  async function assess() {
    await action(async () => {
      invalidate();
      evaluation.value = await engine.request<Evaluation>("assess", {
        mapping: JSON.parse(JSON.stringify(mapping.value)),
        jobs: JSON.parse(JSON.stringify(jobs.value)),
      });
      selected.value = jobs.value[0].id;
      display.value = await engine.request<Display>("view", {
        id: selected.value,
        role: displayRole.value,
        start: 0,
      });
    });
  }
  async function exportCsv() {
    await action(async () => {
      const chunks = await engine.request<ArrayBuffer[]>("export", {
        id: selected.value,
      });
      download(
        chunks,
        `${jobs.value.find((j) => j.id === selected.value)!.ruleId}-results.csv`,
        "text/csv;charset=utf-8",
      );
    });
  }
  async function exportEvidence() {
    await action(async () => {
      const evidence = await engine.request("export-evidence", {
        id: selected.value,
      });
      download(
        [JSON.stringify(evidence, null, 2)],
        "oba-screening-evidence.json",
        "application/json",
      );
    });
  }
  function exportMapping() {
    download(
      [JSON.stringify({ mapping: mapping.value, jobs: jobs.value }, null, 2)],
      "oba-mapping.json",
      "application/json",
    );
  }
  async function clear() {
    await action(async () => {
      reset();
      await engine.request("clear");
    });
  }
  onBeforeUnmount(() => engine.close());
  return {
    ready,
    busy,
    error,
    notice,
    profiles,
    samples,
    data,
    evaluation,
    display,
    jobs,
    selected,
    displayRole,
    mapping,
    required,
    selectedProfile,
    action,
    invalidate,
    upload,
    sample,
    add,
    view,
    assess,
    exportCsv,
    exportMapping,
    exportEvidence,
    clear,
  };
}
