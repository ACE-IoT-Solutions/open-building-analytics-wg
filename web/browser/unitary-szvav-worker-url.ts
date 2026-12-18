/** Test-only reuse of the actual asset, never a prior diagnostic instance identity. */
import { INSTANCE_PARAMETER } from "../performance/szvav-diagnostic/events";
export function freshSZVAVWorkerAssetUrl(href: string): string {
  const fragment = href.indexOf("#");
  const query = href.indexOf("?");
  if (query < 0 || (fragment >= 0 && query > fragment)) return href;
  const end = fragment < 0 ? href.length : fragment;
  const fields = href.slice(query + 1, end).split("&");
  const kept = fields.filter((field) => {
    const key = field.split("=", 1)[0];
    try {
      return decodeURIComponent(key.replace(/\+/g, " ")) !== INSTANCE_PARAMETER;
    } catch {
      return true;
    }
  });
  if (kept.length === fields.length) return href;
  // Preserve every unrelated raw query component, its order and escaping.
  return (
    href.slice(0, query) +
    (kept.length ? "?" + kept.join("&") : "") +
    href.slice(end)
  );
}
