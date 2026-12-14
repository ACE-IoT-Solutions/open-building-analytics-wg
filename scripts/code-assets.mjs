import {
  existsSync,
  mkdirSync,
  readdirSync,
  readFileSync,
  unlinkSync,
  writeFileSync,
} from "node:fs";
/** Build-only deferred source presentation. Never interprets rule logic. */
import { createHash } from "node:crypto";
export const previewLimit = 200;
export function sourceLines(source) {
  if (!source) return [];
  const lines = source.split(/\r\n|\n|\r/);
  if (/\r\n$|\n$|\r$/.test(source)) lines.pop();
  return lines;
}
export function cdlAsset(sourcePath, source, highlighter) {
  if (!/\.jsonld$/.test(sourcePath))
    throw new Error("CDL source presentation expects JSON-LD.");
  JSON.parse(source);
  const lines = sourceLines(source);
  const previewLineCount = Math.min(previewLimit, lines.length);
  const payload = {
    schemaVersion: 1,
    language: "cdl",
    syntax: "json",
    sourcePath,
    source,
    previewHtml: highlighter.codeToHtml(
      lines.slice(0, previewLimit).join("\n"),
      { lang: "json", themes: { light: "github-light", dark: "github-dark" } },
    ),
    sourceBytes: Buffer.byteLength(source),
    lineCount: lines.length,
    previewLineCount,
  };
  const encoded = JSON.stringify(payload) + "\n";
  const sha256 = createHash("sha256").update(encoded).digest("hex");
  const reference = {
    schemaVersion: 1,
    language: "cdl",
    path: `implementation-code/${sha256}.json`,
    sha256,
    bytes: Buffer.byteLength(encoded),
    sourcePath,
    sourceBytes: payload.sourceBytes,
    lineCount: payload.lineCount,
    previewLineCount,
  };
  return { payload, reference, encoded };
}

/** Checks never write; normal generation removes only obsolete owned JSON assets. */
export function synchronizeCodeAssets(directory, assets, check) {
  if (!check) mkdirSync(directory, { recursive: true });
  for (const [name, encoded] of assets) {
    const target = new URL(name, directory);
    if (
      check &&
      (!existsSync(target) || readFileSync(target, "utf8") !== encoded)
    )
      throw new Error(`Stale implementation source asset: ${name}`);
    if (!check) writeFileSync(target, encoded);
  }
  if (existsSync(directory))
    for (const name of readdirSync(directory)) {
      if (!name.endsWith(".json") || assets.has(name)) continue;
      if (check)
        throw new Error(`Obsolete implementation source asset: ${name}`);
      unlinkSync(new URL(name, directory));
    }
}
