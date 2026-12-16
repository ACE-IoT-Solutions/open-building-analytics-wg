export interface Sample {
  phase: "ui" | "worker";
  sample: number;
  elapsedMs: number;
  complete: boolean;
  error?: string;
  nativeJson?: string;
  code?: string;
  path?: string;
  token?: string;
  coldScope: string;
}
export interface ProfileLedger {
  calls: { worker: number; id: number; type: string; requestJson?: string }[];
  snapshots: {
    worker: number;
    id: number;
    token: string;
    rowCount: number;
    segmentCount: number;
  }[];
  errors: { worker: number; id: number; error: unknown }[];
  workers: number;
}
declare global {
  interface Window {
    __retainSZVAVSample: (sample: Sample) => Promise<void>;
    __szvavProfileLedger: ProfileLedger;
  }
}
