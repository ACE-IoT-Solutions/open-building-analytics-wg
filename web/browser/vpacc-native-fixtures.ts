import { readFileSync } from "node:fs";
const root = new URL(
  "../../docs/evidence/vpacc-native-admission/_generated/first-replay/",
  import.meta.url,
);
export const vpaccRequests = readFileSync(
  new URL("requests.jsonl", root),
  "utf8",
)
  .trim()
  .split("\n");
export const vpaccExpected = readFileSync(
  new URL("expectations.jsonl", root),
  "utf8",
)
  .trim()
  .split("\n")
  .map((line) => JSON.parse(line));
export const vpaccCards = [
  "airflow",
  "zone-temperature",
  "reheat-differential",
].map((channel) =>
  JSON.parse(
    readFileSync(
      new URL(
        `../src/data/generated/rule-vpacc.${channel}.json`,
        import.meta.url,
      ),
      "utf8",
    ),
  ),
);
