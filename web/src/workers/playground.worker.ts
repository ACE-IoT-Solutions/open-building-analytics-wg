/** Native evaluation boundary. CSV transport, SI conversion and display/export formatting only. */
import init, {
  run,
  run_source,
  list_rules,
  source_utc_seconds,
  apar_utc_seconds,
  run_apar,
} from "../../pkg/oba_wasm";
import type { RuleOutput } from "../lib/runtime";
import type {
  Profile,
  Mapping,
  Job,
  Envelope,
  Result,
} from "../lib/playground/types";
import { parseCsv, scalar, clock, cell } from "../lib/playground/csv";
import { toSi } from "../lib/playground/units";
import { displayWindow } from "../lib/playground/display";
import { aparBinding, jobProfile } from "../lib/playground/apar";
const ready = init();
let profiles = new Map<string, Profile>();
let headers: string[] = [],
  rows: string[][] = [];
let times: Float64Array = new Float64Array();
const outputs = new Map<
  string,
  {
    job: Job;
    output: RuleOutput;
    columns: Record<string, Float64Array>;
    times: Float64Array;
    originalUtc?: string[];
  }
>();
function requiredProfile(id: string): Profile {
  const profile = profiles.get(id);
  if (!profile) throw new Error(`Unavailable native rule: ${id}`);
  return profile;
}
function dataset(bytes: ArrayBuffer, label: string) {
  outputs.clear();
  times = new Float64Array();
  headers = [];
  rows = [];
  const parsed = parseCsv(bytes);
  headers = parsed.headers;
  rows = parsed.rows;
  return { headers, rowCount: rows.length, preview: rows.slice(0, 3), label };
}
async function assess(mapping: Mapping, jobs: Job[]) {
  outputs.clear();
  if (!rows.length) throw new Error("Load a CSV first.");
  if (!mapping.equipment.trim())
    throw new Error("Choose equipment explicitly.");
  if (!jobs.length || jobs.length > 20)
    throw new Error("Choose between one and twenty configured jobs.");
  if (new Set(jobs.map((j) => j.id)).size !== jobs.length)
    throw new Error("Duplicate job IDs.");
  const index = headers.indexOf(mapping.timestamp.column);
  if (index < 0 || !["iso", "unix"].includes(mapping.timestamp.format))
    throw new Error("Map the timestamp and its format explicitly.");
  const sourceSelected = jobs.some(
    (job) => requiredProfile(job.ruleId).profileId,
  );
  const aparSelected = jobs.some(
    (job) => requiredProfile(job.ruleId).aparPolicyId,
  );
  if ((sourceSelected || aparSelected) && mapping.timestamp.format !== "iso")
    throw new Error(
      "Source and APAR CSV clocks require explicit UTC ISO text; direct typed-f64 APIs have separate documented clock subsets.",
    );
  // Validate Source lexical precision/calendar before ANY floating timestamp parsing.
  const sourceTimes = sourceSelected
    ? source_utc_seconds(rows.map((row) => row[index]))
    : undefined;
  const aparTimes = aparSelected
    ? apar_utc_seconds(rows.map((row) => row[index]))
    : undefined;
  const canonicalSelected = jobs.some(
    (job) =>
      !requiredProfile(job.ruleId).profileId &&
      !requiredProfile(job.ruleId).aparPolicyId,
  );
  times = canonicalSelected
    ? Float64Array.from(rows, (r, i) => {
        try {
          return clock(r[index], mapping.timestamp.format);
        } catch (error) {
          throw new Error(`Row ${i + 2}: ${(error as Error).message}`);
        }
      })
    : sourceTimes || aparTimes!;
  for (let i = 1; i < times.length; i++)
    if (times[i] <= times[i - 1])
      throw new Error(
        `Row ${i + 2}: timestamps must be strictly increasing; duplicates are unsupported.`,
      );
  const cache = new Map<string, Float64Array>(),
    results: Result[] = [];
  const started = performance.now();
  // Validate every job and binding before running any rule.
  for (const job of jobs) {
    const profile = jobProfile(requiredProfile(job.ruleId), job);
    if (
      !profile.equipment.some((equipment) =>
        mapping.equipment.split("+").includes(equipment),
      )
    )
      throw new Error(`Equipment does not match ${profile.id}.`);
    for (const role of profile.roles) {
      const binding = mapping.roles[role.name];
      if ((!binding || !binding.column) && role.optional) continue;
      if (!binding || !headers.includes(binding.column))
        throw new Error(
          `Map required role ${role.name}; no evidence is inferred.`,
        );
      toSi(0, binding.unit, role);
    }
    if (
      Object.keys(job.params).some(
        (name) => !profile.parameters.some((p) => p.name === name),
      )
    )
      throw new Error("Unknown numeric parameter.");
    for (const p of profile.parameters) {
      const value =
        job.params[p.name] ?? (profile.profileId ? p.default : undefined);
      if (
        !Number.isFinite(value) ||
        (p.min !== undefined && value < p.min) ||
        (p.max !== undefined && value > p.max)
      )
        throw new Error(`Invalid explicit parameter ${p.name}.`);
    }
  }
  for (const job of jobs) {
    const profile = jobProfile(requiredProfile(job.ruleId), job),
      columns: Record<string, Float64Array> = Object.create(null);
    for (const role of profile.roles) {
      const optionalBinding = mapping.roles[role.name];
      if (role.optional && !optionalBinding?.column) {
        columns[role.name] = new Float64Array(rows.length).fill(NaN);
        continue;
      }
      const binding = mapping.roles[role.name],
        column = headers.indexOf(binding.column),
        key = JSON.stringify([role.name, binding.column, binding.unit]);
      if (!cache.has(key))
        cache.set(
          key,
          Float64Array.from(rows, (row) =>
            toSi(scalar(row[column]), binding.unit, role),
          ),
        );
      columns[role.name] = cache.get(key)!;
    }
    const jobTimes = profile.aparPolicyId
      ? aparTimes!
      : profile.profileId
        ? sourceTimes!
        : times;
    const identityColumn = headers.indexOf("equipment_id");
    const output = (
      profile.aparPolicyId
        ? run_apar(
            job.ruleId,
            jobTimes,
            columns,
            job.params,
            aparBinding(job),
            identityColumn < 0
              ? undefined
              : rows.map((row) => row[identityColumn]),
          )
        : profile.profileId
          ? run_source(
              job.ruleId,
              jobTimes,
              columns,
              job.params,
              identityColumn < 0
                ? undefined
                : rows.map((row) => row[identityColumn]),
            )
          : run(job.ruleId, jobTimes, columns, job.params)
    ) as RuleOutput;
    outputs.set(job.id, {
      job,
      output,
      columns,
      times: jobTimes,
      ...(profile.aparPolicyId
        ? { originalUtc: rows.map((row) => row[index]) }
        : {}),
    });
    results.push({
      id: job.id,
      ruleId: job.ruleId,
      summary: output.summary,
      samples: jobTimes.length,
      ...(output.profileId
        ? { profileId: output.profileId, sourceSummary: output.sourceSummary }
        : {}),
    });
    await new Promise((resolve) => setTimeout(resolve, 0));
  }
  return {
    results,
    milliseconds: performance.now() - started,
    rowCount: rows.length,
  };
}
function view(id: string, role: string, start: number) {
  const result = outputs.get(id);
  if (!result) throw new Error("Evaluate this configuration first.");
  const profile = requiredProfile(result.job.ruleId),
    selected = profile.roles.find((r) => r.name === role) || profile.roles[0];
  const display = displayWindow(
    result.times,
    result.columns[selected.name],
    result.output,
    selected.name,
    selected.unit,
    start,
    result.output.sourceExecution?.fixedSourceLiterals.clockMaxGapSeconds ??
      (profile.aparPolicyId ? 60 : result.job.params.maxGapSeconds),
    profile.aparPolicyId ? 60 : undefined,
  );
  const execution = result.output.sourceExecution;
  if (execution && result.output.profileId) {
    // Transfer one inspected original row, never the full captured history to the UI.
    return {
      ...display,
      source: {
        profileId: result.output.profileId,
        summary: result.output.sourceSummary ?? null,
        execution: {
          version: execution.version,
          wireParameters: execution.wireParameters,
          explicitCanonicalOverrideKeys:
            execution.explicitCanonicalOverrideKeys,
          explicitWireOverrideKeys: execution.explicitWireOverrideKeys,
          fixedSourceLiterals: execution.fixedSourceLiterals,
          suppression: execution.suppression,
          heldTotalsMicroseconds: execution.heldTotalsMicroseconds,
          clockMicroseconds: [execution.clockMicroseconds[display.start]],
          operandProvenance: Object.fromEntries(
            Object.entries(execution.operandProvenance).map(([key, values]) => [
              key,
              [values[display.start]],
            ]),
          ),
        },
      },
    };
  }
  return display;
}
function exportResult(id: string) {
  const item = outputs.get(id);
  if (!item) throw new Error("Evaluate before export.");
  const { output, job, times } = item,
    names = Object.keys(output.diagnostics);
  const chunks: ArrayBuffer[] = [];
  let lines = [
    [
      "timestamp_unix_seconds",
      ...(item.originalUtc ? ["timestamp_utc_original"] : []),
      ...(output.profileId ? ["timestamp_utc_microseconds"] : []),
      "job",
      "rule",
      "raw",
      "confirmed",
      ...names,
    ].join(","),
  ];
  const flush = () => {
    chunks.push(new TextEncoder().encode(lines.join("\r\n") + "\r\n").buffer);
    lines = [];
  };
  const label = (v: number) => (v < 0 ? "" : v === 1 ? "true" : "false");
  for (let i = 0; i < times.length; i++) {
    lines.push(
      [
        times[i],
        ...(item.originalUtc ? [item.originalUtc[i]] : []),
        ...(output.profileId
          ? [output.sourceExecution!.clockMicroseconds[i]]
          : []),
        job.id,
        job.ruleId,
        label(output.raw[i]),
        label(output.confirmed[i]),
        ...names.map((name) =>
          Number.isFinite(output.diagnostics[name][i])
            ? output.diagnostics[name][i]
            : "",
        ),
      ]
        .map(cell)
        .join(","),
    );
    if (lines.length >= 2000) flush();
  }
  if (lines.length) flush();
  return chunks;
}
self.onmessage = async ({ data }: MessageEvent<Envelope>) => {
  try {
    await ready;
    const p = data.payload as Record<string, unknown>;
    let result: unknown;
    if (data.type === "boot") {
      const compiled = new Map(
        (
          list_rules() as {
            id: string;
            pipeline: { profile?: { id: string }; apar?: { policyId: string } };
          }[]
        ).map((card) => [
          card.id,
          {
            source: card.pipeline.profile?.id,
            apar: card.pipeline.apar?.policyId,
          },
        ]),
      );
      if (
        (p.profiles as Profile[]).some(
          (profile) =>
            !compiled.has(profile.id) ||
            compiled.get(profile.id)?.source !== profile.profileId ||
            compiled.get(profile.id)?.apar !== profile.aparPolicyId,
        )
      )
        throw new Error(
          "Rule metadata does not match the preloaded native compute asset.",
        );
      profiles = new Map(
        (p.profiles as Profile[]).map((profile) => [profile.id, profile]),
      );
      result = true;
    } else if (data.type === "load")
      result = dataset(p.bytes as ArrayBuffer, p.label as string);
    else if (data.type === "assess")
      result = await assess(p.mapping as Mapping, p.jobs as Job[]);
    else if (data.type === "view")
      result = view(p.id as string, p.role as string, p.start as number);
    else if (data.type === "export") result = exportResult(p.id as string);
    else if (data.type === "clear") {
      rows = [];
      headers = [];
      times = new Float64Array();
      outputs.clear();
      result = true;
    } else throw new Error("Unknown playground request.");
    self.postMessage(
      { requestId: data.requestId, result },
      data.type === "export" ? (result as ArrayBuffer[]) : [],
    );
  } catch (error) {
    self.postMessage({
      requestId: data.requestId,
      error: error instanceof Error ? error.message : String(error),
    });
  }
};
