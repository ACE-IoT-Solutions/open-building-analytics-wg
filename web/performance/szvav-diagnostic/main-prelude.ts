import { installMainIdentity } from "./main-identity";
if ("__obaSzvavMainDiagnostic" in window)
  throw Error("Duplicate diagnostic main prelude");
Object.defineProperty(window, "__obaSzvavMainDiagnostic", {
  value: installMainIdentity(window),
  configurable: false,
});
