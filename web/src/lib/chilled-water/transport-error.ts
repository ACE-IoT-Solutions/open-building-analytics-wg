import type { Reply } from "./protocol";

/** Error structured cloning drops custom fields; send an explicit plain RPC record. */
export function rpcFailure(error: unknown): NonNullable<Reply["error"]> {
  if (
    error &&
    typeof error === "object" &&
    "code" in error &&
    typeof error.code === "string"
  ) {
    return {
      code: error.code,
      message:
        "message" in error && typeof error.message === "string"
          ? error.message
          : String(error),
      ...("nativeJson" in error && typeof error.nativeJson === "string"
        ? { nativeJson: error.nativeJson }
        : {}),
    };
  }
  return { code: "worker_transport", message: String(error) };
}
