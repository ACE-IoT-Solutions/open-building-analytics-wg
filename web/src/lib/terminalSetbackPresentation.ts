/** Read-only original-observation metadata; no evaluator or browser carrier. */
export interface TerminalSetbackPresentation {
  profileId: string;
  namedAvailability: "not_implemented" | "implemented";
  globalAvailability: "not_implemented";
  qualification: string;
  provenance: string;
  readiness: string;
  authority: { url: string; sha256: string };
  sourceFiles: {
    name: string;
    path: string;
    url: string;
    sha256: string;
    bytes: number;
    preview: string | null;
  }[];
  parameters: {
    name: string;
    label: string;
    unit: string;
    default: number;
    description: string;
    min: null;
    max: null;
    domain: "finite-binary64";
  }[];
  figures: {
    kind: string;
    title: string;
    alt: string;
    url: string;
    width: number;
    height: number;
  }[];
  examples: {
    id: string;
    title: string;
    kind: string;
    minimum: boolean;
    epoch: string;
    files: { name: string; url: string; sha256: string }[];
  }[];
}
