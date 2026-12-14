import type { CodeAsset, CodeAssetReference } from "./generated/cards";
const cache = new Map<string, Promise<CodeAsset>>();
const encoder = new TextEncoder();
function fail(): never {
  throw new Error("Implementation source could not be verified.");
}
function lineCount(source: string): number {
  return source
    ? source.split(/\r\n|\n|\r/).length - (/\r\n$|\n$|\r$/.test(source) ? 1 : 0)
    : 0;
}
function validateReference(ref: CodeAssetReference): void {
  if (
    ref.schemaVersion !== 1 ||
    ref.language !== "cdl" ||
    !/^[a-f0-9]{64}$/.test(ref.sha256) ||
    ref.path !== `implementation-code/${ref.sha256}.json` ||
    typeof ref.sourcePath !== "string" ||
    !ref.sourcePath.endsWith(".jsonld") ||
    !Number.isSafeInteger(ref.bytes) ||
    ref.bytes <= 0 ||
    !Number.isSafeInteger(ref.sourceBytes) ||
    ref.sourceBytes < 0 ||
    !Number.isSafeInteger(ref.lineCount) ||
    ref.lineCount < 0 ||
    ref.previewLineCount !== Math.min(200, ref.lineCount)
  )
    fail();
}
function validatePayload(value: unknown, ref: CodeAssetReference): CodeAsset {
  if (!value || typeof value !== "object") fail();
  const payload = value as CodeAsset;
  if (
    payload.schemaVersion !== 1 ||
    payload.language !== "cdl" ||
    payload.syntax !== "json" ||
    payload.sourcePath !== ref.sourcePath ||
    typeof payload.source !== "string" ||
    typeof payload.previewHtml !== "string" ||
    payload.sourceBytes !== ref.sourceBytes ||
    payload.lineCount !== ref.lineCount ||
    payload.previewLineCount !== ref.previewLineCount ||
    encoder.encode(payload.source).byteLength !== ref.sourceBytes ||
    lineCount(payload.source) !== ref.lineCount
  )
    fail();
  return payload;
}
/** Memory-only cache. Authenticate the whole response before parsing HTML. */
export async function loadCodeAsset(
  ref: CodeAssetReference,
  base: URL,
  fetcher: typeof fetch = fetch,
): Promise<CodeAsset> {
  validateReference(ref);
  const url = new URL(ref.path, base);
  if (url.origin !== base.origin || !url.pathname.startsWith(base.pathname))
    fail();
  const key = `${url.href}:${JSON.stringify(ref)}`;
  let pending = cache.get(key);
  if (!pending) {
    pending = (async () => {
      const response = await fetcher(url, {
        cache: "no-store",
        redirect: "error",
      });
      if (!response.ok)
        throw new Error("Implementation source is unavailable. Try again.");
      const bytes = await response.arrayBuffer();
      if (bytes.byteLength !== ref.bytes) fail();
      const digest = await crypto.subtle.digest("SHA-256", bytes);
      const hex = Array.from(new Uint8Array(digest), (byte) =>
        byte.toString(16).padStart(2, "0"),
      ).join("");
      if (hex !== ref.sha256) fail();
      return validatePayload(
        JSON.parse(new TextDecoder("utf-8", { fatal: true }).decode(bytes)),
        ref,
      );
    })();
    cache.set(key, pending);
  }
  try {
    return await pending;
  } catch (failure) {
    if (cache.get(key) === pending) cache.delete(key);
    throw failure;
  }
}
